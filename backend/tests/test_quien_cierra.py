"""Quien cierra la ronda: la ultima baja de las rondas que terminan por eliminacion (ficha 143)."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.analytics.metrics import PLAYER_LEAVE

from .factories import ME, make_event, make_match, make_round, make_round_player

MATES = [f"mate{i}" for i in range(4)]
RIVALES = [f"rival{i}" for i in range(5)]


class QuienCierraTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def _ronda(self, eventos, *, won=True, side="Attack", win_condition="KilledOpponents", mi_lado=None):
        """Ronda 5v5 con tu fila; `eventos` es (actor, target) o (actor, target, kind)."""
        rnd = make_round(self.match, self.numero, side=side, won=won)
        self.numero += 1
        if rnd.win_condition != win_condition:
            rnd.win_condition = win_condition
            rnd.save(update_fields=["win_condition"])
        rival_side = "Defense" if side == "Attack" else "Attack"
        # `RoundPlayer.won` no admite nulo: en una ronda sin ganador la fila va en False
        ganada = bool(won)
        mia = make_round_player(rnd, kills=0, won=ganada)
        if mi_lado is not None:
            # la fabrica pone el lado de la ronda si le pasan uno vacio
            mia.side = mi_lado
            mia.save(update_fields=["side"])
        for nick in MATES:
            make_round_player(rnd, username=nick, is_me=False, won=ganada)
        for nick in RIVALES:
            make_round_player(rnd, username=nick, is_me=False, team_index=1, side=rival_side, won=not ganada)
        for orden, evento in enumerate(eventos):
            actor, target, *resto = evento
            make_event(rnd, orden, actor, target, kind=resto[0] if resto else "Kill")
        return rnd

    def _fila(self, data, lado="total"):
        fila = next(f for f in data["sides"] if f["side"] == lado)
        return (
            fila["won_rounds"], fila["closed"], fila["closed_pct"],
            fila["lost_rounds"], fila["last_to_fall"], fila["last_to_fall_pct"],
        )

    def test_cierras_una_ganada_y_otra_la_cierra_un_companero(self):
        self._ronda([("mate0", "rival0"), (ME, "rival1")])
        self._ronda([(ME, "rival0"), ("mate1", "rival1")])
        self.assertEqual(self._fila(agg.closing_kills()), (2, 1, 50.0, 0, 0, None))

    def test_caes_ultimo_en_una_perdida(self):
        self._ronda([("rival0", "mate0"), ("rival1", ME)], won=False)
        self._ronda([("rival0", ME), ("rival1", "mate1")], won=False)
        self.assertEqual(self._fila(agg.closing_kills()), (0, 0, None, 2, 1, 50.0))

    def test_las_ganadas_por_objetivo_o_tiempo_no_entran(self):
        self._ronda([(ME, "rival0")], win_condition="DefusedBomb")
        self._ronda([(ME, "rival0")], win_condition="Time")
        self._ronda([(ME, "rival0")], win_condition="")
        self._ronda([(ME, "rival0")], won=None)
        data = agg.closing_kills()
        self.assertEqual(self._fila(data), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 0)

    def test_una_ultima_baja_que_es_teamkill_queda_fuera_y_suma_a_unknown(self):
        self._ronda([(ME, "rival0"), ("mate0", "mate1")])
        self._ronda([("rival0", ME), ("rival1", "rival2")], won=False)
        data = agg.closing_kills()
        self.assertEqual(self._fila(data), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 2)

    def test_una_muerte_sin_autor_o_un_abandono_al_final_quedan_fuera(self):
        self._ronda([(ME, "rival0"), ("", "rival1")])
        self._ronda([(ME, "rival0"), ("", "rival1", "Death")])
        self._ronda([(ME, "rival0"), ("", "rival1", PLAYER_LEAVE)])
        data = agg.closing_kills()
        self.assertEqual(self._fila(data), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 3)

    def test_un_intercambio_final_que_cierra_el_equipo_equivocado_suma_a_unknown(self):
        # una trampa o un gadget mata despues de que la ronda ya estaba decidida
        self._ronda([(ME, "rival0"), ("rival0", "mate0")])
        self._ronda([("rival0", ME), (ME, "rival0")], won=False)
        data = agg.closing_kills()
        self.assertEqual(self._fila(data), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 2)

    def test_un_suicidio_al_final_no_es_caer_ultimo_ante_un_rival(self):
        self._ronda([("rival0", "mate0"), (ME, ME)], won=False)
        data = agg.closing_kills()
        self.assertEqual(self._fila(data), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 1)

    def test_un_evento_que_no_es_baja_no_corre_el_cierre(self):
        self._ronda([(ME, "rival0"), ("mate0", "", "OperatorSwap")])
        self.assertEqual(self._fila(agg.closing_kills()), (1, 1, 100.0, 0, 0, None))

    def test_la_ultima_baja_es_la_de_mayor_order(self):
        self._ronda([(ME, "rival0"), ("mate0", "rival1")])
        self.assertEqual(self._fila(agg.closing_kills()), (1, 0, 0.0, 0, 0, None))

    def test_ronda_sin_feed_suma_a_unknown(self):
        self._ronda([])
        data = agg.closing_kills()
        self.assertEqual(self._fila(data), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 1)

    def test_parte_por_lado_y_suma_el_total(self):
        self._ronda([(ME, "rival0")], side="Attack")
        self._ronda([("rival0", ME)], side="Defense", won=False)
        self._ronda([("mate0", "rival0")], side="Defense")
        self._ronda([(ME, "rival0")], mi_lado="")
        data = agg.closing_kills()
        self.assertEqual(self._fila(data, "Attack"), (1, 1, 100.0, 0, 0, None))
        self.assertEqual(self._fila(data, "Defense"), (1, 0, 0.0, 1, 1, 100.0))
        self.assertEqual(self._fila(data), (3, 2, 66.7, 1, 1, 100.0))

    def test_filtro_de_lado_aplica_sobre_tu_fila(self):
        self._ronda([(ME, "rival0")], side="Attack")
        self._ronda([("rival0", ME)], side="Defense", won=False)
        data = agg.closing_kills(side="Attack")
        self.assertEqual(self._fila(data), (1, 1, 100.0, 0, 0, None))
        self.assertEqual(self._fila(data, "Defense"), (0, 0, None, 0, 0, None))

    def test_sin_rondas_no_rompe(self):
        data = agg.closing_kills()
        self.assertEqual([f["side"] for f in data["sides"]], ["Attack", "Defense", "total"])
        for lado in ("Attack", "Defense", "total"):
            self.assertEqual(self._fila(data, lado), (0, 0, None, 0, 0, None))
        self.assertEqual(data["unknown"], 0)

    def test_consultas_constantes(self):
        self._ronda([(ME, "rival0")])
        with self.assertNumQueries(3):
            agg.closing_kills()
        for _ in range(5):
            self._ronda([("rival0", ME)], won=False)
        with self.assertNumQueries(3):
            agg.closing_kills()

    def test_api_duels_closing_responde_con_filtros(self):
        self._ronda([(ME, "rival0")])
        url = "/api/duels/closing/"
        respuesta = self.client.get(url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self._fila(respuesta.json()), (1, 1, 100.0, 0, 0, None))
        self.assertEqual(self.client.get(url, {"until": "foo"}).status_code, 200)
        self.assertEqual(self.client.get(url, {"side": "Defense"}).json()["sides"][2]["won_rounds"], 0)
