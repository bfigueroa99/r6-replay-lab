"""Tests de quien gano la ronda cuando el marcador no lo dice (`pydissect.ganador`).

Sin base ni `.rec`: las reglas sobre datos planos, y `mirar_ronda_siguiente`
sobre el lector falso de `test_round_end`.
"""

from __future__ import annotations

from django.test import SimpleTestCase

from pydissect import events, ganador, stats
from pydissect.constants import (
    ATTACK,
    DEFENSE,
    DEFUSER_PLANT_COMPLETE,
    KILLED_OPPONENTS,
    TIME,
    Y9S3,
    Y9S4,
)

from .test_round_end import LectorFalso, kill, resultado


def ronda(numero: int, antes: tuple[int, int], despues: tuple[int, int], feed=(),
          nombres=("ENEMY TEAM", "YOUR TEAM"), version=Y9S4) -> LectorFalso:
    r = LectorFalso(version=version, score=despues)
    r.header["roundNumber"] = numero
    for equipo, puntos, nombre in zip(r.teams, antes, nombres, strict=True):
        equipo.update(startingScore=puntos, name=nombre)
    r.match_feedback = list(feed)
    events.round_end(r)
    return r


def origen(r: LectorFalso) -> str:
    return r.header["winnerSource"]


class ReglasTests(SimpleTestCase):
    def test_el_marcador_pide_que_suba_uno_solo(self):
        for antes, despues, esperado in (
            ([0, 0], [1, 0], 0), ([2, 1], [2, 2], 1), ([1, 1], [1, 1], None), ([0, 0], [1, 1], None),
        ):
            with self.subTest(antes=antes, despues=despues):
                self.assertEqual(ganador.por_marcador(antes, despues), esperado)

    def test_la_ronda_siguiente_pide_que_suba_uno_solo_y_de_a_uno(self):
        for antes, siguiente, esperado in (
            ([1, 2], [2, 2], 0),
            ([1, 2], [1, 3], 1),
            ([1, 2], [2, 3], None),  # suben los dos
            ([1, 2], [3, 2], None),  # salto de dos
            ([1, 2], [0, 3], None),  # uno baja
            ([1, 2], [0, 0], None),  # el campo no vino
            ([1, 2], [1, 2], None),
        ):
            with self.subTest(antes=antes, siguiente=siguiente):
                self.assertEqual(ganador.por_ronda_siguiente(antes, siguiente), esperado)

    def test_la_eliminacion_con_el_ataque_muerto_tras_un_plant_no_decide(self):
        equipos = [("a", 0), ("b", 1)]
        roles = [ATTACK, DEFENSE]
        self.assertEqual(ganador.por_eliminacion(equipos, {"a"}, roles, False), 1)
        self.assertIsNone(ganador.por_eliminacion(equipos, {"a"}, roles, True))
        self.assertEqual(ganador.por_eliminacion(equipos, {"b"}, roles, True), 0)
        self.assertIsNone(ganador.por_eliminacion(equipos, {"a", "b"}, roles, False))
        # un equipo sin jugadores no esta muerto
        self.assertIsNone(ganador.por_eliminacion([("b", 1)], set(), roles, False))


class RondaSiguienteTests(SimpleTestCase):
    def test_la_ronda_siguiente_dice_quien_gano(self):
        muda = ronda(0, (0, 0), (0, 0))
        self.assertEqual((origen(muda), resultado(muda)), ("unknown", [(False, ""), (False, "")]))
        events.mirar_ronda_siguiente([muda, ronda(1, (1, 0), (1, 1))])
        self.assertEqual(origen(muda), "next")
        self.assertEqual([t["won"] for t in muda.teams], [True, False])

    def test_la_ronda_siguiente_tambien_da_la_condicion(self):
        # mueren los diez: el feed no desempata, pero si el rival cayo entero es eliminacion
        todos = [kill("B0", f"A{n}") for n in range(5)] + [kill("A0", f"B{n}") for n in range(5)]
        for feed, condicion in ((todos, KILLED_OPPONENTS), ([], TIME)):
            with self.subTest(condicion=condicion):
                muda = ronda(0, (0, 0), (0, 0), feed)
                events.mirar_ronda_siguiente([muda, ronda(1, (0, 1), (1, 1))])
                self.assertEqual(resultado(muda), [(False, ""), (True, condicion)])

    def test_lo_que_decide_el_feed_no_lo_cambia_la_ronda_siguiente(self):
        # el ataque (equipo 0) murio entero sin un plant leido; la siguiente dice que gano igual
        del_feed = ronda(0, (0, 0), (0, 0), [kill("B0", f"A{n}") for n in range(5)])
        events.mirar_ronda_siguiente([del_feed, ronda(1, (1, 0), (1, 1))])
        self.assertEqual(origen(del_feed), "feed")
        self.assertEqual([t["won"] for t in del_feed.teams], [False, True])

    def test_lo_que_decide_el_marcador_no_lo_cambia_la_ronda_siguiente(self):
        r = ronda(0, (0, 0), (1, 0))
        events.mirar_ronda_siguiente([r, ronda(1, (0, 1), (1, 1))])
        self.assertEqual((origen(r), r.teams[0]["won"]), ("score", True))

    def test_con_un_hueco_no_se_usa_la_siguiente(self):
        muda = ronda(0, (0, 0), (0, 0))
        events.mirar_ronda_siguiente([muda, ronda(2, (1, 0), (1, 1))])
        self.assertEqual(origen(muda), "unknown")

    def test_con_los_equipos_cruzados_no_se_usa_la_siguiente(self):
        muda = ronda(0, (0, 0), (0, 0))
        cruzada = ronda(1, (1, 0), (1, 1), nombres=("YOUR TEAM", "ENEMY TEAM"))
        events.mirar_ronda_siguiente([muda, cruzada])
        self.assertEqual(origen(muda), "unknown")

    def test_antes_de_y9s4_la_siguiente_no_se_mira(self):
        vieja = ronda(0, (0, 0), (0, 0), version=Y9S3)
        antes = resultado(vieja)
        events.mirar_ronda_siguiente([vieja, ronda(1, (1, 0), (1, 1), version=Y9S3)])
        self.assertEqual(resultado(vieja), antes)
        self.assertNotIn("winnerSource", vieja.header)


class PlantSinAutorTests(SimpleTestCase):
    def test_un_plant_sin_autor_no_es_de_un_jugador_sin_nombre(self):
        for version in (Y9S3, Y9S4):
            with self.subTest(version=version):
                r = LectorFalso(version=version, score=(0, 1))
                r.players[0]["username"] = ""
                r.match_feedback = [{"type": DEFUSER_PLANT_COMPLETE, "username": ""}]
                events.round_end(r)
                self.assertEqual(resultado(r), [(False, ""), (True, TIME)])


class UnoContraVariosTests(SimpleTestCase):
    def _stats(self, score) -> list[int]:
        r = ronda(0, (0, 0), score, [kill("B0", f"A{n}") for n in range(4)])
        r.scoreboard = []
        return [s["1vX"] for s in stats.player_round_stats(r)]

    def test_sin_ganador_nadie_tiene_1vx_en_el_parser(self):
        # A4 queda solo: con su equipo ganador es un 1v5, y sin ganador no es nada
        self.assertEqual(self._stats((1, 0))[4], 5)
        self.assertEqual(self._stats((0, 0)), [0] * 10)
