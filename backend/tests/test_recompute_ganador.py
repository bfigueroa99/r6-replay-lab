"""`recompute` deja quien gano cada ronda igual que releer los `.rec`.

Los `.rec` son sinteticos pero el parser y el import los leen de verdad. Cada
ronda de la partida se decide por un camino distinto; despues se rompe la base
como la dejaba la regla vieja (un ganador supuesto) y se la recalcula.
"""

from __future__ import annotations

import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase

from pydissect.constants import Y9S4
from replays.ingest import import_match_folder
from replays.models import Event, Match, Round, RoundPlayer
from replays.recompute import recompute

from .test_ingest import _baja, escribir_partida
from .test_pydissect import DEFAULT_PLAYERS

# DEFAULT_PLAYERS: el rival (equipo 0) y vos (equipo 1), uno por lado y sin rol en la cabecera
YO = DEFAULT_PLAYERS[0]["playername"]
RIVAL = DEFAULT_PLAYERS[1]["playername"]

#: El timer del defuser en cero, con un id que no es de nadie: plant sin autor.
PLANT = b"\x22\xa9\xc8\x58\xd9" + b"\x040.00" + b"\x00" * 34 + b"\x09\x09\x09\x09"

AVISO_VIEJO = (
    "En R3, R4 y R5 el marcador del replay no dice quién ganó y el feed de bajas tampoco: "
    "su resultado puede estar mal."
)

PARTIDA = [
    ((0, 0), (0, 1), _baja(RIVAL, YO)),  # marcador: gane yo, aunque el feed diga otra cosa
    ((0, 1), (0, 1), _baja(RIVAL, YO)),  # feed: gano el rival
    ((1, 1), (1, 1), b""),  # ronda siguiente: gano el rival
    ((2, 1), (2, 1), PLANT + _baja(YO, RIVAL)),  # nadie: el ataque murio tras un plant
    ((2, 1), (3, 2), b""),  # nadie: suben los dos y no hay siguiente
]

RONDA = ("number", "my_team_won", "win_condition", "win_condition_certain", "possible_plant",
         "teams", "score_before", "score_after", "clock_start", "clock_end", "my_side", "site")


def foto() -> dict:
    """Todo lo guardado, sin los ids que cambian al reimportar."""
    sin_id = [f.name for f in RoundPlayer._meta.fields if f.name not in ("id", "round")]
    return {
        "rondas": list(Round.objects.order_by("number").values(*RONDA)),
        "jugadores": list(
            RoundPlayer.objects.order_by("round__number", "username").values(
                "round__number", *sin_id
            )
        ),
        "eventos": list(
            Event.objects.order_by("round__number", "order").values(
                "round__number", "kind", "actor_name", "target_name", "traded"
            )
        ),
        "partida": list(Match.objects.values("warnings", "won", "my_score", "opponent_score")),
    }


def como_la_regla_vieja() -> None:
    """Deja la base como antes: a falta de ganador, uno supuesto (aca siempre yo)."""
    for rnd in Round.objects.filter(number__gte=1):
        rnd.teams = [{**t, "won": bool(t["mine"])} for t in rnd.teams]
        rnd.my_team_won = True
        rnd.win_condition, rnd.win_condition_certain = "ObjectiveOrTime", False
        rnd.possible_plant = True
        rnd.save()
        rnd.players.update(won=False, one_vx=0)
        rnd.players.filter(is_me=True).update(won=True, one_vx=1)
    partida = Match.objects.get()
    partida.warnings = [partida.warnings[0], AVISO_VIEJO]
    partida.save()


class RecomputeGanadorTests(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # sin perfil del grabador, `is_me` sale de su id: la cabecera no trae los perfiles
        self.carpeta = escribir_partida(
            Path(tmp.name), PARTIDA,
            recordingprofileid="", recordingplayerid=DEFAULT_PLAYERS[0]["playerid"],
        )
        self._importar()
        self.assertEqual(RoundPlayer.objects.filter(is_me=True, username=YO).count(), 5)

    def _importar(self) -> None:
        res = import_match_folder(self.carpeta, force=True)
        self.assertTrue(res.ok, res.message)

    def _ganadas(self) -> list[bool | None]:
        return list(Round.objects.order_by("number").values_list("my_team_won", flat=True))

    def test_recompute_deja_lo_mismo_que_reimportar(self):
        importada = foto()
        # una ronda por cada origen: si no, la igualdad no probaria la regla
        self.assertEqual(self._ganadas(), [True, False, False, None, None])
        como_la_regla_vieja()
        self.assertNotEqual(foto(), importada)
        recompute()
        self.assertEqual(foto(), importada)
        self._importar()
        self.assertEqual(foto(), importada)

    def test_sobre_lo_importado_hoy_no_cambia_nada(self):
        antes = foto()
        result = recompute()
        self.assertFalse(result.changed)
        self.assertEqual(result.without_winner, 2)
        self.assertEqual(foto(), antes)

    def test_es_idempotente(self):
        como_la_regla_vieja()
        self.assertTrue(recompute().changed)
        self.assertFalse(recompute().changed)

    def test_dry_run_dice_cuantas_y_no_escribe(self):
        como_la_regla_vieja()
        antes = foto()
        anunciado = recompute(dry_run=True)
        self.assertEqual(foto(), antes)
        self.assertEqual(
            (anunciado.winners_changed, anunciado.warnings_changed, anunciado.without_winner),
            (4, 1, 2),
        )
        salida = StringIO()
        call_command("recompute", "--dry-run", stdout=salida)
        self.assertIn("4 rondas (ganador o condicion)", salida.getvalue())
        self.assertIn("1 partidas (avisos)", salida.getvalue())
        self.assertIn("2 rondas quedan sin ganador", salida.getvalue())
        self.assertEqual(foto(), antes)
        # lo que anuncia es lo que despues escribe
        self.assertEqual(recompute(), anunciado)

    def test_sin_los_dos_marcadores_no_se_toca(self):
        como_la_regla_vieja()
        for vacio in ({"score_after": []}, {"score_before": []}):
            with self.subTest(**vacio):
                Round.objects.update(score_before=[0, 0], score_after=[0, 0])
                Round.objects.update(**vacio)
                antes = foto()
                result = recompute()
                self.assertEqual((result.winners_changed, result.warnings_changed), (0, 0))
                self.assertEqual(foto()["rondas"], antes["rondas"])
                self.assertEqual(foto()["partida"], antes["partida"])
                self.assertEqual(self._ganadas(), [True] * 5)

    def test_antes_de_y9s4_no_se_toca(self):
        como_la_regla_vieja()
        Match.objects.update(code_version=Y9S4 - 1)
        antes = foto()
        result = recompute()
        self.assertEqual((result.winners_changed, result.warnings_changed), (0, 0))
        self.assertEqual(foto()["rondas"], antes["rondas"])
        self.assertEqual(foto()["partida"][0]["warnings"][1:], [AVISO_VIEJO])

    def test_los_otros_avisos_quedan_en_su_orden(self):
        nuevos = Match.objects.get().warnings[1:]  # el primero es otro: no hay perfil
        self.assertEqual(len(nuevos), 2)
        como_la_regla_vieja()
        for viejos, esperado in (
            (["uno", AVISO_VIEJO, "dos"], ["uno", *nuevos, "dos"]),
            (["uno"], ["uno", *nuevos]),
        ):
            with self.subTest(viejos=viejos):
                Match.objects.update(warnings=viejos)
                recompute()
                self.assertEqual(Match.objects.get().warnings, esperado)

    def test_un_plant_sin_autor_importado_antes_lo_decide_el_feed(self):
        """El limite aceptado: el import viejo no guardaba ese plant."""
        Event.objects.filter(kind="DefuserPlantComplete").delete()
        recompute()
        # sin el plant a la vista, el ataque muerto entero le da la ronda a la defensa
        self.assertEqual(self._ganadas(), [True, False, False, True, None])
        self._importar()
        self.assertEqual(self._ganadas(), [True, False, False, None, None])

    def test_un_hueco_no_deja_usar_la_ronda_siguiente(self):
        Round.objects.filter(number=3).delete()
        recompute()
        self.assertIsNone(Round.objects.get(number=2).my_team_won)

    def test_con_los_equipos_cruzados_no_usa_la_ronda_siguiente(self):
        siguiente = Round.objects.get(number=3)
        nombres = [t["name"] for t in siguiente.teams]
        siguiente.teams = [
            {**t, "name": n} for t, n in zip(siguiente.teams, reversed(nombres), strict=True)
        ]
        siguiente.save()
        recompute()
        self.assertIsNone(Round.objects.get(number=2).my_team_won)

    def test_una_muerte_sin_autor_cuenta_para_la_eliminacion(self):
        antes = Match.objects.get().warnings
        Event.objects.filter(round__number=1, kind="Kill").update(
            kind="Death", actor_name=YO, target_name=""
        )
        recompute()
        # la siguiente da el mismo ganador: que lo decidio el feed se ve en el aviso
        self.assertIs(Round.objects.get(number=1).my_team_won, False)
        self.assertEqual(Match.objects.get().warnings, antes)

    def test_fuera_de_bomba_no_usa_el_feed(self):
        Match.objects.update(gamemode="SecureArea")
        recompute()
        self.assertFalse([a for a in Match.objects.get().warnings if "eliminación" in a])

    def test_una_desactivacion_empezada_tambien_dice_que_hubo_plant(self):
        Event.objects.filter(kind="DefuserPlantComplete").update(kind="DefuserDisableStart")
        recompute()
        self.assertIsNone(Round.objects.get(number=3).my_team_won)

    def test_una_partida_excluida_se_corrige_y_sigue_excluida(self):
        importada = foto()
        como_la_regla_vieja()
        Match.objects.update(excluded=True)
        recompute()
        self.assertEqual(foto(), importada)
        self.assertTrue(Match.objects.get().excluded)

    def test_el_1vx_de_una_ronda_sin_marcadores_sale_de_lo_que_muestra_la_app(self):
        # como `seed_demo`: sin `score_after` ni `won`, solo `my_team_won`
        rnd = Round.objects.get(number=3)
        for gane, esperado in ((True, 1), (None, 0)):
            with self.subTest(gane=gane):
                Round.objects.filter(pk=rnd.pk).update(
                    score_after=[], my_team_won=gane,
                    teams=[{"name": "a", "mine": False}, {"name": "b", "mine": True}],
                )
                recompute()
                self.assertEqual(rnd.players.get(is_me=True).one_vx, esperado)
