"""Tests de la importacion: deteccion de carpetas, idempotencia e integracion."""

from __future__ import annotations

import io
import os
import tempfile
import time
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from pydissect.constants import Y9S4
from replays.ingest import (
    find_match_folders,
    folder_is_settled,
    import_match_folder,
    scan_and_import,
)
from replays.models import Event, ImportLog, Match, Player, Round, RoundPlayer

from .test_pydissect import DEFAULT_PLAYERS, build_rec


def escribir_ronda(carpeta: Path, numero: int, *, hace: float = 3600) -> Path:
    """Un `.rec` que el parser lee de verdad; gano todas y la 3 cierra 4-0."""
    carpeta.mkdir(parents=True, exist_ok=True)
    rec = carpeta / f"{carpeta.name}-R{numero:02d}.rec"
    rec.write_bytes(
        build_rec(
            {
                "id": carpeta.name,
                "roundnumber": str(numero),
                "startingteamscore0": "0",
                "startingteamscore1": str(numero),
                "teamscore0": "0",
                "teamscore1": str(numero + 1),
            }
        )
    )
    escrito = time.time() - hace
    os.utime(rec, (escrito, escrito))
    return rec


class FolderDetectionTests(TestCase):
    def setUp(self):
        import tempfile

        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def _folder(self, name: str, files: list[str]) -> Path:
        folder = self.root / name
        folder.mkdir()
        for f in files:
            (folder / f).write_bytes(b"x")
        return folder

    def test_ignora_carpetas_sin_rec(self):
        self._folder("Match-vacia", [])
        self._folder("Match-buena", ["a-R01.rec"])
        self._folder("otra-cosa", ["a-R01.rec"])
        names = [f.name for f in find_match_folders(self.root)]
        self.assertEqual(names, ["Match-buena"])

    def test_carpeta_inexistente_devuelve_vacio(self):
        self.assertEqual(find_match_folders(self.root / "nope"), [])

    def test_partida_recien_escrita_no_esta_lista(self):
        folder = self._folder("Match-fresca", ["a-R01.rec"])
        self.assertFalse(folder_is_settled(folder, quiet_seconds=300))
        self.assertTrue(folder_is_settled(folder, quiet_seconds=0))

    def test_partida_vieja_esta_lista(self):
        folder = self._folder("Match-vieja", ["a-R01.rec"])
        old = time.time() - 600
        os.utime(folder / "a-R01.rec", (old, old))
        self.assertTrue(folder_is_settled(folder, quiet_seconds=60))

    def test_error_de_parseo_queda_registrado(self):
        folder = self._folder("Match-corrupta", ["a-R01.rec"])
        result = import_match_folder(folder)
        self.assertFalse(result.ok)
        self.assertEqual(Match.objects.count(), 0)
        entry = ImportLog.objects.first()
        self.assertFalse(entry.ok)
        self.assertIn("InvalidFile", entry.message)


class RealImportTests(TestCase):
    """Integracion completa. Corre si R6_TEST_REPLAY_DIR apunta a un MatchReplay."""

    def setUp(self):
        raw = os.environ.get("R6_TEST_REPLAY_DIR", "")
        if not raw or not Path(raw).exists():
            self.skipTest("define R6_TEST_REPLAY_DIR con una carpeta de replays")
        self.root = Path(raw)
        self.folders = find_match_folders(self.root)
        if not self.folders:
            self.skipTest("la carpeta no tiene partidas")

    def test_importa_y_es_idempotente(self):
        folder = self.folders[0]
        first = import_match_folder(folder)
        self.assertTrue(first.ok, first.message)
        self.assertGreater(first.rounds, 0)

        matches = Match.objects.count()
        rounds = Round.objects.count()
        self.assertEqual(rounds, first.rounds)

        second = import_match_folder(folder)
        self.assertTrue(second.ok)
        self.assertEqual(Match.objects.count(), matches)
        self.assertEqual(Round.objects.count(), rounds)

    def test_datos_coherentes(self):
        import_match_folder(self.folders[0])
        match = Match.objects.first()
        self.assertTrue(match.map_name)
        self.assertTrue(match.match_id)
        self.assertEqual(match.rounds_count, match.rounds.count())

        me = Player.objects.filter(is_me=True)
        self.assertEqual(me.count(), 1)

        for rnd in match.rounds.all():
            self.assertIn(rnd.my_side, ("Attack", "Defense"))
            mine = rnd.players.filter(is_me=True)
            self.assertEqual(mine.count(), 1, f"ronda {rnd.number}")
            self.assertEqual(mine.first().side, rnd.my_side)
            # los dos equipos tienen roles opuestos
            roles = {t["role"] for t in rnd.teams}
            self.assertEqual(roles, {"Attack", "Defense"})

        # cada kill del feed tiene que tener victima muerta en las stats
        for event in Event.objects.filter(kind="Kill"):
            victim = RoundPlayer.objects.filter(
                round=event.round, username=event.target_name
            ).first()
            if victim:
                self.assertTrue(victim.died, f"{event.target_name} deberia estar muerto")

        # la apertura devuelta es la marca `traded` del primer Kill de la ronda
        for rnd in match.rounds.all():
            primer_kill = rnd.events.filter(kind="Kill").order_by("order").first()
            for fila in rnd.players.filter(opening_kill_traded=True):
                self.assertIsNotNone(primer_kill, f"ronda {rnd.number} sin Kill")
                self.assertTrue(fila.opening_kill)
                self.assertTrue(primer_kill.traded)
                self.assertEqual(primer_kill.actor_name, fila.username)
            if primer_kill and primer_kill.traded:
                autor = rnd.players.filter(username=primer_kill.actor_name, opening_kill=True)
                for fila in autor:
                    self.assertTrue(fila.opening_kill_traded, f"ronda {rnd.number}")

    def test_scan_salta_lo_ya_importado(self):
        scan_and_import(self.root, quiet_seconds=0, limit=1)
        imported = Match.objects.count()
        self.assertGreaterEqual(imported, 1)
        again = scan_and_import(self.root, quiet_seconds=0, limit=1)
        self.assertEqual(Match.objects.count(), imported + len([r for r in again if r.created]))


def _ronda(numero: int, mio: int, suyo: int) -> dict:
    """Una ronda sin jugadores ni eventos: alcanza para el marcador final."""
    return {
        "matchID": "sintetica",
        "roundNumber": numero,
        "recordingPlayer": "yo",
        "matchType": {"name": "Ranked"},
        "codeVersion": Y9S4,
        "teams": [{"score": mio, "role": "Attack"}, {"score": suyo, "role": "Defense"}],
        "players": [],
        "matchFeedback": [],
    }


class ResultadoAlImportarTests(TestCase):
    """El resultado sale de la regla del tipo, no de quien tiene mas rondas."""

    def _importar(self, mio: int, suyo: int) -> Match:
        rondas = [_ronda(n, min(mio, n + 1), 0) for n in range(mio + suyo - 1)]
        rondas.append(_ronda(mio + suyo - 1, mio, suyo))
        lector = mock.Mock()
        lector.read.return_value.to_dict.return_value = {"rounds": rondas}
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        carpeta = Path(tmp.name) / "Match-sintetica"
        carpeta.mkdir()
        with mock.patch("replays.ingest.MatchReader", return_value=lector):
            resultado = import_match_folder(carpeta)
        self.assertTrue(resultado.ok, resultado.message)
        return Match.objects.get(match_id="sintetica")

    def test_una_ranked_tres_a_dos_se_importa_sin_resultado(self):
        partida = self._importar(3, 2)
        self.assertIsNone(partida.won)
        self.assertEqual(partida.result, "incompleta")

    def test_una_ranked_cuatro_a_dos_se_importa_como_victoria(self):
        self.assertIs(self._importar(4, 2).won, True)


def _baja(autor: str, victima: str) -> bytes:
    """Un paquete de baja del feed, con la forma que lee `read_match_feedback`."""

    def nick(texto: str) -> bytes:
        return bytes([len(texto)]) + texto.encode()

    return (
        b"\x59\x34\xe5\x8b\x04"
        + b"\x00" * 38
        + b"\x00\x22\xd9\x13\x3c\xba"
        + nick(autor)
        + b"\x00" * 15
        + nick(victima)
        + b"\x00" * 56
        + b"\x00"
    )


def escribir_partida(
    raiz: Path, rondas: list[tuple[tuple[int, int], tuple[int, int], bytes]], **extra: str
) -> Path:
    """Cada ronda es (marcador antes, marcador despues, feed), con el rival primero.

    `extra` son pares de la cabecera que se pisan en todas las rondas.
    """
    carpeta = raiz / "Match-muda"
    carpeta.mkdir()
    for n, (antes, despues, feed) in enumerate(rondas):
        props = {
            "roundnumber": str(n),
            "recordingprofileid": DEFAULT_PLAYERS[0]["profileid"],
            "startingteamscore0": str(antes[0]),
            "startingteamscore1": str(antes[1]),
            "teamscore0": str(despues[0]),
            "teamscore1": str(despues[1]),
            **extra,
        }
        rec = build_rec(props, payload=feed + b"relleno")
        (carpeta / f"Match-muda-R{n + 1:02d}.rec").write_bytes(rec)
    return carpeta


class AvisoDeGanadorTests(TestCase):
    """De los `.rec` a la base: que rondas no traen un ganador legible."""

    # DEFAULT_PLAYERS: el rival (equipo 0) y vos (equipo 1), uno por lado
    RIVAL = DEFAULT_PLAYERS[1]["playername"]
    YO = DEFAULT_PLAYERS[0]["playername"]

    def _importar(self, rondas: list[tuple[tuple[int, int], tuple[int, int], bytes]]) -> Match:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        carpeta = escribir_partida(Path(tmp.name), rondas)
        res = import_match_folder(carpeta)
        self.assertTrue(res.ok, res.message)
        return Match.objects.get()

    def test_avisa_que_rondas_no_traen_ganador_legible(self):
        gano_yo = _baja(self.YO, self.RIVAL)
        gano_rival = _baja(self.RIVAL, self.YO)
        partida = self._importar(
            [
                ((0, 0), (0, 1), gano_rival),  # manda el marcador, aunque el feed diga otra cosa
                ((0, 1), (0, 1), gano_rival),  # feed: la regla vieja me la daba a mi
                ((0, 1), (1, 2), gano_yo),  # feed: la regla vieja se la daba al rival
                ((1, 2), (1, 2), b""),  # nadie lo dice
            ]
        )
        self.assertEqual(
            list(partida.rounds.order_by("number").values_list("my_team_won", flat=True)),
            [True, False, True, None],
        )
        self.assertEqual(
            partida.warnings,
            [
                "En R2 y R3 el marcador del replay no dice quién ganó: se tomó la eliminación "
                "que muestra el feed de bajas.",
                "En R4 el marcador del replay no dice quién ganó, y tampoco el feed de bajas ni "
                "la ronda siguiente: no cuenta como ganada ni como perdida.",
            ],
        )
        muda = partida.rounds.get(number=3)
        self.assertEqual(
            (muda.win_condition, muda.win_condition_certain, muda.possible_plant),
            ("", False, False),
        )
        self.assertEqual([t["won"] for t in muda.teams], [False, False])
        self.assertEqual(set(muda.players.values_list("won", "one_vx")), {(False, 0)})

    def test_el_aviso_de_varias_sin_ganador_va_en_plural(self):
        partida = self._importar([((0, 0), (0, 0), b""), ((0, 0), (1, 1), b"")])
        self.assertEqual(
            partida.warnings,
            [
                "En R1 y R2 el marcador del replay no dice quién ganó, y tampoco el feed de bajas "
                "ni la ronda siguiente: no cuentan como ganadas ni como perdidas.",
            ],
        )

    def test_una_ronda_que_decide_la_siguiente_no_lleva_aviso(self):
        partida = self._importar([((0, 0), (0, 0), b""), ((1, 0), (1, 1), b"")])
        primera, segunda = partida.rounds.order_by("number")
        self.assertEqual((primera.my_team_won, segunda.my_team_won), (False, True))
        self.assertEqual(primera.win_condition, "ObjectiveOrTime")
        self.assertEqual(partida.warnings, [])

    def test_sin_rondas_mudas_no_hay_aviso(self):
        partida = self._importar([((0, 0), (0, 1), b""), ((0, 1), (1, 1), b"")])
        self.assertEqual(partida.warnings, [])


#: Se le tapa `signal`: si no, el comando se queda con el Ctrl+C de la suite.
WATCH = "replays.management.commands.watch_replays"


class PartidaAMediasTests(TestCase):
    """Una partida que entro sin todas sus rondas se completa cuando llegan."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        self.carpeta = self.raiz / "Match-a"
        ctx = self.settings(REPLAY_DIR=str(self.raiz), IMPORT_QUIET_SECONDS=60)
        ctx.enable()
        self.addCleanup(ctx.disable)

    def _importar(self, *numeros: int) -> Match:
        for numero in numeros:
            escribir_ronda(self.carpeta, numero)
        self.assertEqual([r.message for r in scan_and_import(self.raiz)], ["ok"])
        return Match.objects.get()

    def _numeros(self) -> list[int]:
        return list(Round.objects.order_by("number").values_list("number", flat=True))

    def test_la_ronda_que_llega_tarde_se_suma(self):
        a_medias = self._importar(1, 2)
        self.assertIsNone(a_medias.won)

        completa = self._importar(3)
        self.assertEqual(completa.pk, a_medias.pk)
        self.assertEqual(self._numeros(), [1, 2, 3])
        self.assertEqual(completa.rounds_count, 3)
        self.assertEqual((completa.my_score, completa.opponent_score), (4, 0))
        self.assertIs(completa.won, True)

    def test_una_carpeta_sin_cambios_no_se_vuelve_a_leer(self):
        self._importar(1, 2)
        self.assertEqual(scan_and_import(self.raiz), [])
        self.assertEqual(ImportLog.objects.count(), 1)

    def test_una_carpeta_con_nombre_de_rec_no_la_deja_pendiente(self):
        self._importar(1, 2)
        (self.carpeta / "copia.rec").mkdir()
        self.assertEqual(scan_and_import(self.raiz, quiet_seconds=0), [])

    def test_con_menos_rec_que_rondas_no_se_toca_nada(self):
        self._importar(1, 2, 3)
        next(self.carpeta.glob("*-R01.rec")).unlink()
        self.assertEqual(scan_and_import(self.raiz), [])
        self.assertEqual(self._numeros(), [1, 2, 3])

    def test_una_excluida_sigue_excluida_al_completarse(self):
        self._importar(1, 2)
        Match.objects.update(excluded=True)
        self.assertTrue(self._importar(3).excluded)
        self.assertEqual(self._numeros(), [1, 2, 3])

    def test_un_rec_nuevo_ilegible_no_borra_lo_guardado(self):
        self._importar(1, 2)
        escribir_ronda(self.carpeta, 3).write_bytes(b"")
        with self.assertLogs("replays.ingest", level="ERROR"):
            resultados = scan_and_import(self.raiz, quiet_seconds=0)
        self.assertEqual([r.ok for r in resultados], [False])
        self.assertEqual(self._numeros(), [1, 2])

    def test_con_la_partida_en_juego_no_entra(self):
        self._importar(1, 2)
        escribir_ronda(self.carpeta, 3, hace=5)
        self.assertEqual(scan_and_import(self.raiz, quiet_seconds=60), [])
        self.assertEqual(self._numeros(), [1, 2])

    def test_dos_carpetas_con_el_mismo_nombre_no_se_pisan(self):
        """La misma carpeta puede venir de dos raices: vale la mas completa."""
        self._importar(1, 2)
        Match.objects.create(
            match_id="otra",
            folder="Match-a",
            played_at=Match.objects.get().played_at,
            rounds_count=1,
        )
        self.assertEqual(scan_and_import(self.raiz), [])

    def test_status_la_cuenta_como_pendiente_hasta_completarla(self):
        def status():
            data = self.client.get("/api/import/status/").json()
            return data["folders_on_disk"], data["folders_imported"], data["pending"]

        self._importar(1, 2)
        self.assertEqual(status(), (1, 1, []))
        escribir_ronda(self.carpeta, 3)
        self.assertEqual(status(), (1, 0, ["Match-a"]))
        scan_and_import(self.raiz)
        self.assertEqual(status(), (1, 1, []))

    def test_watch_replays_tambien_la_completa(self):
        self._importar(1, 2)
        escribir_ronda(self.carpeta, 3)
        with mock.patch(f"{WATCH}.signal.signal"):
            call_command("watch_replays", "--once", stdout=io.StringIO())
        self.assertEqual(self._numeros(), [1, 2, 3])

    def test_watch_replays_espera_a_que_la_partida_termine(self):
        self._importar(1, 2)
        escribir_ronda(self.carpeta, 3, hace=5)
        salida = io.StringIO()
        with mock.patch(f"{WATCH}.signal.signal"):
            call_command("watch_replays", "--once", stdout=salida)
        self.assertIn("partida en curso", salida.getvalue())
        self.assertEqual(self._numeros(), [1, 2])

    def test_watch_replays_no_reintenta_en_cada_vuelta_lo_que_no_pudo_leer(self):
        self._importar(1, 2)
        escribir_ronda(self.carpeta, 3).write_bytes(b"")
        vueltas = 0

        def dormir(_segundos):
            nonlocal vueltas
            vueltas += 1
            if vueltas == 3:
                raise KeyboardInterrupt

        with (
            self.settings(IMPORT_QUIET_SECONDS=0),
            mock.patch(f"{WATCH}.signal.signal"),
            mock.patch(f"{WATCH}.time.sleep", dormir),
            self.assertLogs("replays.ingest", level="ERROR"),
            self.assertRaises(KeyboardInterrupt),
        ):
            call_command("watch_replays", "--interval", "1", stdout=io.StringIO())
        self.assertEqual(ImportLog.objects.filter(ok=False).count(), 1)
