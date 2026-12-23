"""Tu media en el mapa, sin la partida que se mira: contra que se compara en su detalle."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player


class MediaDelMapaTests(TestCase):
    def setUp(self):
        self.n = 0

    def _partida(self, *rondas, **match):
        """Una partida con una ronda por `(ganada, bajas, murio)`."""
        self.n += 1
        partida = make_match(map_name=match.pop("map_name", "Bank"), index=self.n, **match)
        for i, (ganada, bajas, murio) in enumerate(rondas):
            make_round_player(make_round(partida, i, won=ganada), kills=bajas, died=murio)
        return partida

    def _media(self, partida):
        resp = self.client.get(f"/api/matches/{partida.pk}/")
        self.assertEqual(resp.status_code, 200)
        return resp.json()["map_average"]

    def test_la_propia_partida_no_entra_en_su_media(self):
        esta = self._partida(*[(True, 3, False)] * 4)
        self._partida(*[(False, 0, True)] * 4)
        media = self._media(esta)
        self.assertEqual((media["matches"], media["rounds"]), (1, 4))
        self.assertEqual((media["winrate"], media["kpr"], media["kst_pct"]), (0.0, 0.0, 0.0))

    def test_junta_las_rondas_y_no_promedia_las_partidas(self):
        esta = self._partida((True, 1, True))
        self._partida((True, 2, True), (True, 2, True))
        self._partida(*[(False, 0, True)] * 6)
        media = self._media(esta)
        # promediando las dos partidas daria 50 %, 1.0 y 50 %
        self.assertEqual((media["matches"], media["rounds"]), (2, 8))
        self.assertEqual((media["winrate"], media["kpr"], media["kst_pct"]), (25.0, 0.5, 25.0))

    def test_las_excluidas_no_entran(self):
        esta = self._partida((True, 1, True))
        self._partida((True, 1, True))
        self._partida(*[(False, 0, True)] * 5, excluded=True)
        media = self._media(esta)
        self.assertEqual((media["matches"], media["rounds"], media["winrate"]), (1, 1, 100.0))

    def test_una_excluida_se_compara_con_las_que_cuentan(self):
        esta = self._partida(*[(False, 0, True)] * 5, excluded=True)
        self._partida((True, 1, True), (False, 1, True))
        media = self._media(esta)
        self.assertEqual((media["matches"], media["rounds"], media["winrate"]), (1, 2, 50.0))

    def test_dos_versiones_del_mapa_no_se_mezclan(self):
        esta = self._partida((True, 1, True), map_name="Consulate", map_id=2)
        self._partida(*[(False, 0, True)] * 3, map_name="Consulate", map_id=1)
        self._partida((True, 1, True), map_name="Consulate", map_id=2)
        self._partida((True, 1, True), map_name="Border", map_id=2)
        media = self._media(esta)
        self.assertEqual((media["matches"], media["rounds"], media["winrate"]), (1, 1, 100.0))

    def test_unica_partida_en_el_mapa(self):
        esta = self._partida((True, 1, True))
        self._partida((True, 1, True), map_name="Border")
        self.assertEqual(self._media(esta), {
            "matches": 0, "rounds": 0, "winrate": None, "kst_pct": None, "kpr": None,
            "rating": None, "min_rounds": agg.MEDIA_MAPA_MIN_RONDAS,
        })

    def test_los_ratings_comparten_base(self):
        esta = self._partida(*[(True, 3, False)] * 3)
        self._partida(*[(False, 0, True)] * 5)
        # corre el 1.00 del historial: con una base propia por mapa no cuadraria
        self._partida(*[(True, 1, False)] * 4, map_name="Border")
        datos = self.client.get(f"/api/matches/{esta.pk}/").json()
        mapa = next(f for f in agg.by_map() if f["slug"] == "bank")
        junto = (datos["my_totals"]["rating"] * 3 + datos["map_average"]["rating"] * 5) / 8
        self.assertAlmostEqual(junto, mapa["rating"], delta=0.01)

    def test_una_consulta_mas_que_los_totales(self):
        esta = self._partida((True, 1, True))
        self._partida((True, 1, True))
        with self.assertNumQueries(1):
            agg.media_del_mapa(esta, baseline=1.0)
