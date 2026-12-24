"""A cuantos vengas: de los companeros que cayeron contigo vivo, quien los vengo (ficha 167)."""

from __future__ import annotations

from django.test import SimpleTestCase, TestCase

from replays.analytics import aggregates as agg
from replays.analytics.metrics import companeros_por_vengar
from replays.models import RoundPlayer
from replays.recompute import recompute

from .factories import ME, make_event, make_match, make_round, make_round_player

TEAM_OF = {"yo": 0, "a1": 0, "a2": 0, "r1": 1, "r2": 1}


def kill(actor: str, target: str, *, traded: bool = False) -> dict:
    return {"kind": "Kill", "actor": actor, "target": target, "traded": traded}


class ReglaTests(SimpleTestCase):
    def _calcular(self, *eventos: dict, yo: str | None = "yo") -> list[str]:
        return companeros_por_vengar(list(eventos), TEAM_OF, yo)

    def test_tu_otro_o_nadie(self):
        self.assertEqual(self._calcular(kill("r1", "a1", traded=True), kill("yo", "r1")), ["me"])
        self.assertEqual(self._calcular(kill("r1", "a1", traded=True), kill("a2", "r1")), ["other"])
        self.assertEqual(self._calcular(kill("r1", "a1")), ["nobody"])

    def test_matarlo_fuera_de_la_ventana_es_nadie(self):
        # `traded` manda: la ventana ya se aplico al importar
        self.assertEqual(self._calcular(kill("r1", "a1"), kill("yo", "r1")), ["nobody"])

    def test_el_vengador_es_el_primero_que_mata_al_rival(self):
        # el feed repite la baja sobre r1: el trade es del primero
        eventos = [kill("r1", "a1", traded=True), kill("a2", "r1"), kill("yo", "r1")]
        self.assertEqual(self._calcular(*eventos), ["other"])

    def test_la_baja_de_un_rival_sobre_el_asesino_no_es_la_venganza(self):
        eventos = [kill("r1", "a1", traded=True), kill("r2", "r1"), kill("yo", "r1")]
        self.assertEqual(self._calcular(*eventos), ["me"])

    def test_teamkill_y_muerte_sin_autor_no_son_oportunidad(self):
        self.assertEqual(self._calcular(
            kill("a2", "a1"),
            {"kind": "Death", "actor": "a2", "target": ""},
        ), [])
        # sin fila en la ronda no hay equipo que leer
        self.assertEqual(self._calcular(kill("fantasma", "a1")), [])
        self.assertEqual(self._calcular(kill("r1", "fantasma")), [])
        self.assertEqual(self._calcular(kill("", "a1")), [])

    def test_tu_muerte_y_la_de_un_rival_no_son_oportunidad(self):
        self.assertEqual(self._calcular(kill("yo", "r2"), kill("r1", "yo")), [])

    def test_si_ya_caiste_o_te_fuiste_no_es_oportunidad(self):
        salidas = [
            kill("r2", "yo"),
            {"kind": "Death", "actor": "yo", "target": ""},
            {"kind": "PlayerLeave", "actor": "yo", "target": ""},
        ]
        for salida in salidas:
            with self.subTest(kind=salida["kind"]):
                self.assertEqual(self._calcular(salida, kill("r1", "a1")), [])

    def test_caer_despues_no_borra_la_oportunidad(self):
        self.assertEqual(self._calcular(kill("r1", "a1"), kill("r1", "yo")), ["nobody"])

    def test_sin_tu_fila_no_hay_oportunidades(self):
        self.assertEqual(self._calcular(kill("r1", "a1"), yo="otro"), [])
        self.assertEqual(self._calcular(kill("r1", "a1"), yo=None), [])


class AgregadoTests(TestCase):
    def setUp(self):
        self.partidas = 0

    def _ronda(self, *eventos: tuple[str, str, float], side: str = "Attack", **partida):
        """Ronda propia con `eventos` (autor, victima, reloj); `recompute` llena `traded`."""
        rnd = make_round(make_match(index=self.partidas, **partida), 0, side=side)
        self.partidas += 1
        rival = "Defense" if side == "Attack" else "Attack"
        make_round_player(rnd, username=ME, side=side, kills=0, died=False)
        for nick in ("a1", "a2", "a3"):
            make_round_player(rnd, username=nick, is_me=False, side=side, kills=0, died=False)
        for nick in ("r1", "r2", "r3"):
            make_round_player(rnd, username=nick, is_me=False, side=rival, team_index=1, kills=0,
                              died=False)
        for orden, (autor, victima, reloj) in enumerate(eventos):
            make_event(rnd, orden, autor, victima, clock=reloj)
        return rnd

    def _filas(self, **filters) -> dict[str, dict]:
        return {f["side"]: f for f in agg.avenge_chances(**filters)["rows"]}

    def _conteos(self, side: str = "total", **filters) -> tuple:
        f = self._filas(**filters)[side]
        return f["chances"], f["by_me"], f["by_other"], f["nobody"]

    def test_una_de_cada_una(self):
        self._ronda(("r1", "a1", 100.0), (ME, "r1", 97.0))  # a 3,0 s: el borde cuenta
        self._ronda(("r1", "a1", 100.0), ("a2", "r1", 99.0))
        self._ronda(("r1", "a1", 100.0), (ME, "r1", 96.0))
        recompute(window=3.0)
        fila = self._filas()["total"]
        self.assertEqual(self._conteos(), (3, 1, 1, 1))
        self.assertAlmostEqual(fila["by_me_pct"], 33.3, places=1)
        self.assertAlmostEqual(fila["nobody_pct"], 33.3, places=1)

    def test_dos_vengados_con_una_baja_son_un_trade_kill(self):
        self._ronda(("r1", "a1", 100.0), ("r1", "a2", 99.0), (ME, "r1", 98.0))
        recompute(window=3.0)
        self.assertEqual(self._conteos(), (2, 2, 0, 0))
        self.assertEqual(RoundPlayer.objects.get(is_me=True).trade_kills, 1)

    def test_cambiar_la_ventana_se_aplica_con_recompute(self):
        self._ronda(("r1", "a1", 100.0), (ME, "r1", 95.0))
        recompute(window=3.0)
        with self.settings(TRADE_WINDOW_SECONDS=10):
            self.assertEqual(self._conteos(), (1, 0, 0, 1))
            recompute()
            self.assertEqual(self._conteos(), (1, 1, 0, 0))

    def test_por_lado_y_total(self):
        self._ronda(("r1", "a1", 100.0), (ME, "r1", 99.0), ("r2", "a2", 60.0), side="Defense")
        self._ronda(("r1", "a1", 100.0), side="Attack")
        recompute(window=3.0)
        datos = agg.avenge_chances()
        self.assertEqual([f["side"] for f in datos["rows"]], ["Attack", "Defense", "total"])
        self.assertEqual(self._conteos("Attack"), (1, 0, 0, 1))
        self.assertEqual(self._conteos("Defense"), (2, 1, 0, 1))
        self.assertEqual(self._conteos("total"), (3, 1, 0, 2))

    def test_filtro_de_lado_y_de_mapa(self):
        self._ronda(("r1", "a1", 100.0), side="Attack", map_name="Border")
        self._ronda(("r1", "a1", 100.0), side="Defense", map_name="Bank")
        self.assertEqual(list(self._filas(side="Attack")), ["Attack", "total"])
        self.assertEqual(list(self._filas(map="bank")), ["Defense", "total"])

    def test_una_excluida_no_cuenta(self):
        self._ronda(("r1", "a1", 100.0))
        self._ronda(("r1", "a1", 100.0), excluded=True)
        self.assertEqual(self._conteos(), (1, 0, 0, 1))

    def test_una_ronda_sin_ganador_cuenta(self):
        rnd = self._ronda(("r1", "a1", 100.0))
        rnd.my_team_won = None
        rnd.save(update_fields=["my_team_won"])
        self.assertEqual(self._conteos(), (1, 0, 0, 1))

    def test_29_avisan_y_30_no(self):
        for _ in range(14):
            self._ronda(("r1", "a1", 100.0), ("r1", "a2", 90.0))
        self._ronda(("r1", "a1", 100.0))
        self.assertEqual((self._filas()["total"]["chances"], self._filas()["total"]["low"]), (29, True))
        self._ronda(("r1", "a1", 100.0), side="Defense")
        filas = self._filas()
        self.assertEqual((filas["total"]["chances"], filas["total"]["low"]), (30, False))
        self.assertTrue(filas["Defense"]["low"])

    def test_sin_oportunidades_no_hay_filas(self):
        self.assertEqual(agg.avenge_chances(), {"min_chances": 30, "rows": []})
        self._ronda((ME, "r1", 100.0))
        self.assertEqual(agg.avenge_chances()["rows"], [])

    def test_consultas_constantes(self):
        for rondas in (1, 5):
            for _ in range(rondas):
                self._ronda(("r1", "a1", 100.0), (ME, "r1", 99.0))
            with self.assertNumQueries(3):
                agg.avenge_chances()

    def test_la_api_lo_trae_con_los_filtros(self):
        self._ronda(("r1", "a1", 100.0), side="Attack")
        self._ronda(("r1", "a1", 100.0), side="Defense")
        datos = self.client.get("/api/teammates/", {"side": "Attack"}).json()["avenge_chances"]
        self.assertEqual(datos["min_chances"], 30)
        self.assertEqual([(f["side"], f["chances"]) for f in datos["rows"]], [("Attack", 1), ("total", 1)])
