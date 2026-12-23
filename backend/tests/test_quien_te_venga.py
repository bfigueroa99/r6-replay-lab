"""Quien te venga: por companero, tus muertes que vengo y las que vio vivo sin vengar (ficha 109)."""

from __future__ import annotations

import tempfile
from importlib import import_module
from io import StringIO
from pathlib import Path
from unittest import mock

from django.apps import apps
from django.core.management import call_command
from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.analytics.metrics import annotate_trades, quien_te_venga
from replays.ingest import import_match_folder
from replays.models import RoundPlayer
from replays.recompute import recompute

from .factories import ME, make_event, make_match, make_round, make_round_player

TEAM_OF = {"yo": 0, "amigo": 0, "amigo2": 0, "r1": 1, "r2": 1}


def kill(actor: str, target: str, clock: float = 100.0, **extra) -> dict:
    return {"kind": "Kill", "actor": actor, "target": target, "clock": clock, **extra}


def anotar(eventos: list[dict], window: float = 3.0) -> list[dict]:
    """Corre `annotate_trades` sobre los Kill de `eventos` (los mismos dicts)."""
    metrics = {nick: {} for nick in TEAM_OF}
    annotate_trades([e for e in eventos if e["kind"] == "Kill"], TEAM_OF, metrics, window)
    return eventos


class TradedByTests(TestCase):
    def test_traded_by_es_el_autor_del_kill_vengador(self):
        eventos = anotar([kill("r1", "yo", 100.0), kill("amigo", "r1", 98.0)])
        self.assertTrue(eventos[0]["traded"])
        self.assertEqual(eventos[0]["traded_by"], "amigo")
        self.assertEqual(eventos[1]["traded_by"], "")

    def test_traded_by_se_resetea_al_achicar_la_ventana(self):
        eventos = anotar([kill("r1", "yo", 100.0), kill("amigo", "r1", 98.0)], window=3.0)
        anotar(eventos, window=1.0)
        self.assertFalse(eventos[0]["traded"])
        self.assertEqual(eventos[0]["traded_by"], "")


class QuienTeVengaTests(TestCase):
    def _calcular(self, eventos: list[dict], window: float = 3.0) -> dict:
        return quien_te_venga(anotar(eventos, window), TEAM_OF, "yo")

    def test_vengar_a_los_2_segundos_suma_vengo(self):
        valor = self._calcular([kill("r1", "yo", 100.0), kill("amigo", "r1", 98.0)])
        self.assertEqual(valor, {"amigo": "avenged", "amigo2": "alive_not"})

    def test_5_segundos_con_ventana_3_cuenta_vivo_y_no_vengo(self):
        valor = self._calcular([kill("r1", "yo", 100.0), kill("amigo", "r1", 95.0)])
        self.assertEqual(valor, {"amigo": "alive_not", "amigo2": "alive_not"})

    def test_companero_ya_muerto_no_suma_nada(self):
        valor = self._calcular([
            kill("r2", "amigo2", 110.0),
            kill("r1", "yo", 100.0),
            kill("amigo", "r1", 98.0),
        ])
        self.assertEqual(valor, {"amigo": "avenged"})

    def test_companero_que_se_fue_antes_no_cuenta_vivo(self):
        valor = self._calcular([
            {"kind": "PlayerLeave", "actor": "amigo2", "target": "", "clock": 120.0},
            {"kind": "Death", "actor": "amigo", "target": "", "clock": 110.0},
            kill("r1", "yo", 100.0),
        ])
        self.assertEqual(valor, {})

    def test_el_trade_de_otro_companero_deja_al_resto_vivo_y_no_vengo(self):
        valor = self._calcular([kill("r1", "yo", 100.0), kill("amigo2", "r1", 99.0)])
        self.assertEqual(valor, {"amigo": "alive_not", "amigo2": "avenged"})

    def test_el_que_tambien_mato_pero_sin_el_trade_queda_vivo_y_no_vengo(self):
        # el feed repite la baja sobre r1: `annotate_trades` corta en el primer vengador
        valor = self._calcular([
            kill("r1", "yo", 100.0),
            kill("amigo2", "r1", 99.0),
            kill("amigo", "r1", 98.5),
        ])
        self.assertEqual(valor, {"amigo": "alive_not", "amigo2": "avenged"})

    def test_sin_muerte_tuya_nadie_suma(self):
        self.assertEqual(self._calcular([kill("amigo", "r1", 98.0)]), {})

    def test_muerte_sin_autor_nadie_suma(self):
        valor = self._calcular([{"kind": "Death", "actor": "yo", "target": "", "clock": 100.0}])
        self.assertEqual(valor, {})

    def test_teamkill_nadie_suma(self):
        # tu muerte por teamkill vengada si cuenta en was_traded, aca no
        valor = self._calcular([kill("amigo2", "yo", 100.0), kill("amigo", "amigo2", 99.0)])
        self.assertEqual(valor, {})

    def test_autor_fuera_de_la_ronda_nadie_suma(self):
        self.assertEqual(self._calcular([kill("fantasma", "yo", 100.0)]), {})

    def test_sin_tu_fila_nadie_suma(self):
        eventos = anotar([kill("r1", "yo", 100.0), kill("amigo", "r1", 98.0)])
        self.assertEqual(quien_te_venga(eventos, TEAM_OF, None), {})
        self.assertEqual(quien_te_venga(eventos, TEAM_OF, "otro"), {})


# --------------------------------------------------------------------- base


def ronda_vengada(indice: int, *, gap: float, vengador: str = "amigo"):
    """`r1` me mata a 100 s y `vengador` mata a `r1` `gap` segundos despues."""
    rnd = make_round(make_match(index=indice), 0)
    make_round_player(rnd, username=ME, team_index=0, kills=0, died=True)
    make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=0, died=False)
    make_round_player(rnd, username="amigo2", is_me=False, team_index=0, kills=0, died=False)
    make_round_player(rnd, username="r1", is_me=False, team_index=1, kills=1, died=True)
    make_round_player(rnd, username="r2", is_me=False, team_index=1, kills=0, died=False)
    make_event(rnd, 0, "r1", ME, clock=100.0)
    make_event(rnd, 1, vengador, "r1", clock=100.0 - gap)
    return rnd


def fila(datos: dict, nick: str) -> dict:
    return next(r for r in datos["synergy"] if r["username"] == nick)


class ApiTests(TestCase):
    def test_api_companeros_trae_vengo_y_tasa(self):
        ronda_vengada(0, gap=2.0)
        ronda_vengada(1, gap=5.0)
        ronda_vengada(2, gap=2.0)
        recompute(window=3.0)
        datos = self.client.get("/api/teammates/?min_rounds=1").json()
        amigo = fila(datos, "amigo")
        self.assertEqual(amigo["avenged"], 2)
        self.assertEqual(amigo["alive_not_avenged"], 1)
        self.assertEqual(amigo["avenge_rate"], 66.7)
        amigo2 = fila(datos, "amigo2")
        self.assertEqual(
            (amigo2["avenged"], amigo2["alive_not_avenged"], amigo2["avenge_rate"]),
            (0, 3, 0.0),
        )

    def test_tasa_nula_sin_muertes_con_companeros_vivos(self):
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, team_index=0, kills=1, died=False)
        make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=0, died=False)
        make_round_player(rnd, username="r1", is_me=False, team_index=1, kills=0, died=True)
        make_event(rnd, 0, ME, "r1", clock=100.0)
        recompute(window=3.0)
        amigo = fila(self.client.get("/api/teammates/?min_rounds=1").json(), "amigo")
        self.assertEqual(
            (amigo["avenged"], amigo["alive_not_avenged"], amigo["avenge_rate"]), (0, 0, None)
        )

    def test_la_sinergia_trae_las_mismas_filas_y_muestra_minima(self):
        ronda_vengada(0, gap=2.0)
        recompute(window=3.0)
        self.assertEqual(agg.teammate_synergy(min_rounds=2), [])


class VentanaTests(TestCase):
    def setUp(self):
        ronda_vengada(0, gap=2.0)

    def _recompute(self, ventana: float) -> None:
        with self.settings(TRADE_WINDOW_SECONDS=ventana):
            call_command("recompute", stdout=StringIO())

    def _estado(self) -> tuple[bool, bool, bool]:
        yo = RoundPlayer.objects.get(username=ME)
        amigo = RoundPlayer.objects.get(username="amigo")
        return yo.was_traded, amigo.avenged_me, amigo.alive_not_avenged_me

    def test_cambiar_la_ventana_y_recompute_mueve_vengo_igual_que_was_traded(self):
        self._recompute(3)
        self.assertEqual(self._estado(), (True, True, False))
        self._recompute(1)
        self.assertEqual(self._estado(), (False, False, True))
        self._recompute(10)
        self.assertEqual(self._estado(), (True, True, False))


# --------------------------------------------------------------------- import


def _ronda_importable() -> dict:
    return {
        "matchID": "venganza",
        "roundNumber": 0,
        "recordingPlayer": "yo",
        "recordingProfileID": "pid-yo",
        "matchType": {"name": "Ranked"},
        "teams": [{"score": 1, "role": "Attack", "won": True}, {"score": 0, "role": "Defense"}],
        "clockStart": 180.0,
        "players": [
            {"username": "yo", "teamIndex": 0, "profileID": "pid-yo"},
            {"username": "amigo", "teamIndex": 0, "profileID": "pid-amigo"},
            {"username": "amigo2", "teamIndex": 0, "profileID": "pid-amigo2"},
            {"username": "r1", "teamIndex": 1, "profileID": "pid-r1"},
            {"username": "r2", "teamIndex": 1, "profileID": "pid-r2"},
        ],
        "stats": [],
        "matchFeedback": [
            {"type": {"name": "Kill"}, "username": "r1", "target": "yo", "timeInSeconds": 100.0},
            {"type": {"name": "Kill"}, "username": "amigo", "target": "r1",
             "timeInSeconds": 98.0},
        ],
    }


class ImportTests(TestCase):
    def setUp(self):
        lector = mock.Mock()
        lector.read.return_value.to_dict.return_value = {"rounds": [_ronda_importable()]}
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        carpeta = Path(tmp.name) / "Match-venganza"
        carpeta.mkdir()
        with (
            self.settings(TRADE_WINDOW_SECONDS=3),
            mock.patch("replays.ingest.MatchReader", return_value=lector),
        ):
            resultado = import_match_folder(carpeta)
        self.assertTrue(resultado.ok, resultado.message)

    def _marcas(self) -> dict:
        return {
            p.username: (p.avenged_me, p.alive_not_avenged_me)
            for p in RoundPlayer.objects.all()
        }

    def test_el_import_marca_quien_te_vengo(self):
        self.assertEqual(
            self._marcas(),
            {
                "yo": (False, False), "amigo": (True, False), "amigo2": (False, True),
                "r1": (False, False), "r2": (False, False),
            },
        )

    def test_import_y_recompute_dan_lo_mismo(self):
        self.assertEqual(recompute(window=3.0, dry_run=True).players_changed, 0)

    def test_recompute_llena_lo_importado(self):
        RoundPlayer.objects.update(avenged_me=False, alive_not_avenged_me=False)
        self.assertEqual(recompute(window=3.0).players_changed, 2)
        self.assertEqual(self._marcas()["amigo"], (True, False))
        self.assertEqual(self._marcas()["amigo2"], (False, True))


# --------------------------------------------------------------------- migracion


class MigracionTests(TestCase):
    llenar = staticmethod(
        import_module("replays.migrations.0007_roundplayer_avenged_me").llenar
    )

    def test_migracion_0007_reconstruye_desde_event_sin_recalcular_ventana(self):
        vengada = ronda_vengada(0, gap=2.0)
        tardia = ronda_vengada(1, gap=5.0)
        recompute(window=3.0)  # Event.traded como lo dejo el import
        RoundPlayer.objects.update(avenged_me=False, alive_not_avenged_me=False)

        # la ventana vigente no importa: se copia la marca guardada
        with self.settings(TRADE_WINDOW_SECONDS=1):
            self.llenar(apps, None)

        def marca(rnd, nick):
            p = RoundPlayer.objects.get(round=rnd, username=nick)
            return p.avenged_me, p.alive_not_avenged_me

        self.assertEqual(marca(vengada, "amigo"), (True, False))
        self.assertEqual(marca(vengada, "amigo2"), (False, True))
        self.assertEqual(marca(tardia, "amigo"), (False, True))
        self.assertEqual(marca(tardia, "amigo2"), (False, True))
        self.assertEqual(recompute(window=3.0, dry_run=True).players_changed, 0)

    def test_migracion_0007_no_se_cae_con_ronda_sin_jugadores_ni_eventos(self):
        make_round(make_match(index=0), 0)  # sin jugadores: no entra a la consulta
        rnd = make_round(make_match(index=1), 0)
        make_round_player(rnd, username=ME, team_index=0, kills=0, died=True)
        self.llenar(apps, None)
        self.assertFalse(RoundPlayer.objects.filter(avenged_me=True).exists())

    def test_migracion_0007_con_muerte_sin_autor_y_teamkill_nadie_suma(self):
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, team_index=0, kills=0, died=True)
        make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=1, died=False)
        make_event(rnd, 0, "", ME, kind="Death")
        otra = make_round(make_match(index=1), 0)
        make_round_player(otra, username=ME, team_index=0, kills=0, died=True)
        make_round_player(otra, username="amigo", is_me=False, team_index=0, kills=1, died=False)
        make_event(otra, 0, "amigo", ME)
        self.llenar(apps, None)
        self.assertFalse(RoundPlayer.objects.filter(avenged_me=True).exists())
        self.assertFalse(RoundPlayer.objects.filter(alive_not_avenged_me=True).exists())

    def test_migracion_0007_con_reloj_no_monotono_puede_elegir_otro_vengador(self):
        """Por posicion y sin reloj: con un reloj que sube, `recompute` corrige al vengador."""
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, team_index=0, kills=0, died=True)
        make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=0, died=False)
        make_round_player(rnd, username="amigo2", is_me=False, team_index=0, kills=0, died=False)
        make_round_player(rnd, username="r1", is_me=False, team_index=1, kills=1, died=True)
        make_event(rnd, 0, "r1", ME, clock=100.0)
        make_event(rnd, 1, "amigo2", "r1", clock=101.0)  # el reloj subio: no vale de trade
        make_event(rnd, 2, "amigo", "r1", clock=99.0)
        recompute(window=3.0)
        self.assertTrue(RoundPlayer.objects.get(username="amigo").avenged_me)
        RoundPlayer.objects.update(avenged_me=False, alive_not_avenged_me=False)

        self.llenar(apps, None)
        self.assertTrue(RoundPlayer.objects.get(username="amigo2").avenged_me)
        self.assertFalse(RoundPlayer.objects.get(username="amigo").avenged_me)

        recompute(window=3.0)
        self.assertTrue(RoundPlayer.objects.get(username="amigo").avenged_me)
        self.assertTrue(RoundPlayer.objects.get(username="amigo2").alive_not_avenged_me)


# --------------------------------------------------------------------- seed


#: Totales del seed que afirma el e2e; cambian si cambia `seed_demo`.
SEED_VENGO = 13
SEED_VIVO_Y_NO = 266


class SeedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def test_vengo_del_seed_suma_lo_mismo_que_tus_rondas_tradeadas(self):
        tradeadas = RoundPlayer.objects.filter(is_me=True, was_traded=True).count()
        vengo = RoundPlayer.objects.filter(is_me=False, avenged_me=True).count()
        self.assertEqual(vengo, tradeadas)
        self.assertEqual(vengo, SEED_VENGO)
        self.assertEqual(
            RoundPlayer.objects.filter(is_me=False, alive_not_avenged_me=True).count(),
            SEED_VIVO_Y_NO,
        )
        # los rivales no te vengan
        self.assertFalse(
            RoundPlayer.objects.filter(team_index=1, avenged_me=True).exists()
        )

