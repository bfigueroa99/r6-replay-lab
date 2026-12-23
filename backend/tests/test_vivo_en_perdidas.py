"""Quien sigue vivo cuando la ronda se pierde: tus companeros habituales y tu, en las mismas rondas."""

from __future__ import annotations

from django.test import SimpleTestCase, TestCase

from pydissect import stats
from pydissect.constants import DEATH, EVENT_NAMES, PLAYER_LEAVE
from replays.analytics import aggregates as agg
from replays.analytics.metrics import analyse_round

from .test_ganadas_sin_ti import partidas_juntas, por_nombre, ronda
from .test_player_stats import LectorFalso


class QuienSeFueTests(SimpleTestCase):
    def test_quien_se_fue_sin_caer_figura_vivo(self):
        # Lo que dice `docs/metricas.md` de `survived`: si esto cambia, cambia
        # la definicion. Pasa por el parser porque `died` lo decide el.
        lector = LectorFalso(ganador=1)
        lector.match_feedback = [
            {"type": PLAYER_LEAVE, "username": "A1"},
            {"type": DEATH, "username": "A2"},
        ]
        jugadores = analyse_round(
            {
                "players": lector.players,
                "teams": lector.teams,
                "stats": stats.player_round_stats(lector),
                "matchFeedback": [
                    {**u, "type": {"name": EVENT_NAMES[u["type"]]}} for u in lector.match_feedback
                ],
            }
        )["players"]
        self.assertIs(jugadores["A1"]["survived"], True)
        self.assertIs(jugadores["A2"]["survived"], False)


class VivoEnPerdidasTests(TestCase):
    def test_cuenta_las_perdidas_en_que_el_companero_termino_vivo(self):
        partidas_juntas(("Seba",))
        ronda(won=False, vivos=("Seba",))
        ronda(won=False, vivos=("Seba",))
        ronda(won=False, muertos=("Seba",))
        ronda(won=True, vivos=("Seba",))
        seba = por_nombre(agg.alive_in_losses())["Seba"]
        self.assertEqual((seba["lost_rounds"], seba["alive_at_end"], seba["pct"]), (3, 2, 66.7))

    def test_una_ronda_sin_ganador_no_cuenta(self):
        partidas_juntas(("Seba",))
        ronda(won=None, vivos=("Seba",))
        data = agg.alive_in_losses()
        self.assertEqual((data["me"]["lost_rounds"], data["mates"]), (0, []))

    def test_tu_tasa_en_las_mismas_rondas(self):
        partidas_juntas(("Seba", "Nico"))
        ronda(won=False, caiste=False, vivos=("Seba",), muertos=("Nico",))
        ronda(won=False, vivos=("Seba",))
        ronda(won=False, muertos=("Seba",))
        filas = por_nombre(agg.alive_in_losses())
        self.assertEqual((filas["Seba"]["me_alive"], filas["Seba"]["me_pct"]), (1, 33.3))
        # Nico solo jugo la que sobreviviste: su comparacion no arrastra las otras dos
        self.assertEqual((filas["Nico"]["me_alive"], filas["Nico"]["me_pct"]), (1, 100.0))

    def test_tu_tasa_sobre_todas_tus_perdidas(self):
        # sin habituales: `me` cuenta igual
        ronda(won=False, caiste=False)
        ronda(won=False)
        ronda(won=False)
        ronda(won=True, caiste=False)
        data = agg.alive_in_losses()
        self.assertEqual(data["me"], {"lost_rounds": 3, "alive_at_end": 1, "pct": 33.3})
        self.assertEqual(data["mates"], [])

    def test_un_habitual_que_juega_de_rival_no_suma_esa_ronda(self):
        partidas_juntas(("Seba",))
        ronda(won=False, muertos=("Seba",))
        ronda(won=False, caiste=False, rivales_vivos=("Seba",))
        seba = por_nombre(agg.alive_in_losses())["Seba"]
        self.assertEqual((seba["lost_rounds"], seba["alive_at_end"], seba["me_alive"]), (1, 0, 0))

    def test_un_companero_no_habitual_no_sale(self):
        partidas_juntas(("Seba",))
        # la perdida de abajo es su cuarta partida contigo: una menos que el minimo
        partidas_juntas(("Random",), cuantas=agg.MIN_PARTIDAS_HABITUAL - 2)
        ronda(won=False, vivos=("Seba", "Random"))
        self.assertEqual(list(por_nombre(agg.alive_in_losses())), ["Seba"])

    def test_con_cinco_partidas_justas_ya_es_habitual(self):
        # la perdida de abajo es la quinta: el minimo entra, no hace falta la sexta
        partidas_juntas(("Seba",), cuantas=agg.MIN_PARTIDAS_HABITUAL - 1)
        ronda(won=False, vivos=("Seba",))
        self.assertEqual(list(por_nombre(agg.alive_in_losses())), ["Seba"])

    def test_el_filtro_de_lado_va_sobre_tu_fila(self):
        partidas_juntas(("Seba",))
        ronda(won=False, side="Attack", vivos=("Seba",))
        ronda(won=False, side="Defense", muertos=("Seba",))
        ronda(won=False, side="Defense", muertos=("Seba",))
        data = agg.alive_in_losses(side="Defense")
        seba = por_nombre(data)["Seba"]
        self.assertEqual(data["me"]["lost_rounds"], 2)
        self.assertEqual((seba["lost_rounds"], seba["alive_at_end"], seba["pct"]), (2, 0, 0.0))

    def test_ordena_por_veces_vivo_y_despues_por_perdidas_juntos(self):
        partidas_juntas(("Ana", "Beto", "Caro"))
        ronda(won=False, vivos=("Caro",), muertos=("Beto",))
        ronda(won=False, muertos=("Beto", "Ana"))
        self.assertEqual(
            [f["username"] for f in agg.alive_in_losses()["mates"]], ["Caro", "Beto", "Ana"]
        )

    def test_marca_muestra_chica_debajo_de_diez_rondas(self):
        partidas_juntas(("Seba",))
        for _ in range(9):
            ronda(won=False, vivos=("Seba",))
        self.assertTrue(por_nombre(agg.alive_in_losses())["Seba"]["low_sample"])
        ronda(won=False, vivos=("Seba",))
        data = agg.alive_in_losses()
        self.assertFalse(por_nombre(data)["Seba"]["low_sample"])
        self.assertEqual(data["min_rounds"], 10)

    def test_sin_perdidas_devuelve_ceros_y_sin_filas(self):
        partidas_juntas(("Seba",))
        data = agg.alive_in_losses()
        self.assertEqual(data["me"], {"lost_rounds": 0, "alive_at_end": 0, "pct": None})
        self.assertEqual(data["mates"], [])

    def test_consultas_constantes(self):
        partidas_juntas(("Seba", "Nico", "Chamo"))
        ronda(won=False, vivos=("Seba",))
        with self.assertNumQueries(2):
            self.assertEqual(len(agg.alive_in_losses()["mates"]), 1)
        ronda(won=False, vivos=("Seba", "Nico", "Chamo"))
        with self.assertNumQueries(2):
            self.assertEqual(len(agg.alive_in_losses()["mates"]), 3)

    def test_teammates_devuelve_vivo_en_perdidas(self):
        ronda(won=False, side="Defense", caiste=False)
        ronda(won=False, side="Attack")
        response = self.client.get("/api/teammates/", {"side": "Defense"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["alive_in_losses"]["me"],
            {"lost_rounds": 1, "alive_at_end": 1, "pct": 100.0},
        )
