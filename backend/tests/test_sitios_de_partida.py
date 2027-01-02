"""Los sitios de una partida, contra tu historial en cada uno, en su detalle (ficha 173)."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.models import Round

from .factories import make_match, make_round, make_round_player

A, B = "A Executive, A Archives", "B Lockers, B CCTV"


class SitiosDePartidaTests(TestCase):
    def setUp(self):
        self.n = 0

    def _partida(self, *rondas, **match):
        """Una partida con una ronda por `(sitio, lado, ganada)`; `ganada` None no tiene ganador."""
        self.n += 1
        partida = make_match(map_name=match.pop("map_name", "Bank"), index=self.n, **match)
        for i, (sitio, lado, ganada) in enumerate(rondas):
            rnd = make_round(partida, i, site=sitio, side=lado, won=bool(ganada))
            make_round_player(rnd, won=bool(ganada))
            if ganada is None:
                Round.objects.filter(pk=rnd.pk).update(my_team_won=None)
        return partida

    def _sitios(self, partida) -> dict:
        resp = self.client.get(f"/api/matches/{partida.pk}/")
        self.assertEqual(resp.status_code, 200)
        return resp.json()["sites"]

    def _historial(self, partida) -> list[tuple]:
        return [
            (f["site"], f["side"], f["history"]["rounds"], f["history"]["winrate"])
            for f in self._sitios(partida)["rows"]
        ]

    def test_una_fila_por_sitio_y_lado(self):
        esta = self._partida(
            (B, "Defense", True), (A, "Defense", False), (B, "Defense", None), (A, "Attack", True),
            (B, "Defense", False),
        )
        sitios = self._sitios(esta)
        self.assertEqual(sitios["min_rounds"], agg.MAPA_SITIO_MIN_RONDAS)
        # en el orden en que se jugaron, no por nombre ni por cantidad
        self.assertEqual(
            [(f["site"], f["side"], f["rounds"], f["won"], f["lost"]) for f in sitios["rows"]],
            [(B, "Defense", 3, 1, 1), (A, "Defense", 1, 0, 1), (A, "Attack", 1, 1, 0)],
        )

    def test_las_filas_suman_las_rondas_con_sitio_y_lado(self):
        esta = self._partida(
            (A, "Attack", True), ("", "Attack", True), (A, "", True), (B, "Defense", False), (A, "Attack", False),
        )
        filas = self._sitios(esta)["rows"]
        self.assertEqual([f["rounds"] for f in filas], [2, 1])

    def test_la_propia_partida_no_entra_en_el_historial(self):
        esta = self._partida(*[(A, "Attack", True)] * 3)
        self._partida((A, "Attack", False), (A, "Attack", False))
        self.assertEqual(self._historial(esta), [(A, "Attack", 2, 0.0)])

    def test_las_excluidas_no_entran(self):
        esta = self._partida((A, "Attack", True))
        self._partida((A, "Attack", True))
        self._partida(*[(A, "Attack", False)] * 4, excluded=True)
        self.assertEqual(self._historial(esta), [(A, "Attack", 1, 100.0)])

    def test_una_excluida_se_compara_con_las_que_cuentan(self):
        esta = self._partida(*[(A, "Attack", False)] * 3, excluded=True)
        self._partida((A, "Attack", True), (A, "Attack", False))
        self.assertEqual(self._historial(esta), [(A, "Attack", 2, 50.0)])

    def test_no_mezcla_versiones_del_mapa_ni_lados(self):
        esta = self._partida((A, "Attack", True), map_id=2)
        self._partida((A, "Attack", True), (A, "Defense", False), (B, "Attack", False), map_id=2)
        self._partida(*[(A, "Attack", False)] * 3, map_id=1)
        self._partida(*[(A, "Attack", False)] * 3, map_name="Border", map_id=2)
        self.assertEqual(self._historial(esta), [(A, "Attack", 1, 100.0)])

    def test_14_avisan_y_15_no(self):
        esta = self._partida((A, "Attack", True), (B, "Attack", True))
        self._partida(*[(A, "Attack", True)] * 14, *[(B, "Attack", True)] * 15)
        self.assertEqual([f["history"]["low_sample"] for f in self._sitios(esta)["rows"]], [True, False])

    def test_sin_historial(self):
        esta = self._partida((A, "Attack", True))
        self._partida((A, "Defense", True))
        [fila] = self._sitios(esta)["rows"]
        self.assertEqual(
            fila["history"],
            {"rounds": 0, "rounds_decided": 0, "winrate": None, "low_sample": True},
        )

    def test_sin_sitio_en_ninguna_ronda(self):
        esta = self._partida(("", "Attack", True), ("", "Defense", False))
        self.assertEqual(self._sitios(esta)["rows"], [])
        with self.assertNumQueries(0):
            agg.sitios_de_partida(esta, [{"site": "", "my_side": "Attack", "my_team_won": True}])

    def test_mismo_winrate_que_por_mapa_y_sitio(self):
        """Un mismo sitio no puede decir dos cosas en dos paginas, tampoco con una ronda sin ganador."""
        esta = self._partida((A, "Attack", True), (B, "Defense", True))
        self._partida((A, "Attack", True), (A, "Attack", None), (A, "Attack", False), (B, "Defense", True))
        historial = {(f["site"], f["side"]): f["history"] for f in self._sitios(esta)["rows"]}
        type(esta).objects.filter(pk=esta.pk).update(excluded=True)
        tabla = {(f["site"], f["side"]): f for f in agg.by_site_side()["rows"]}
        self.assertEqual(historial.keys(), tabla.keys())
        for clave, fila in tabla.items():
            self.assertEqual(
                historial[clave],
                {c: fila[c] for c in ("rounds", "rounds_decided", "winrate", "low_sample")},
            )
        self.assertEqual(historial[A, "Attack"]["winrate"], 50.0)

    def test_el_historial_dice_de_cuantas_rondas_con_ganador_sale(self):
        esta = self._partida((A, "Attack", True))
        self._partida(*[(A, "Attack", g) for g in [True] * 3 + [False] * 3 + [None] * 10])
        [fila] = self._sitios(esta)["rows"]
        self.assertEqual(
            fila["history"],
            {"rounds": 16, "rounds_decided": 6, "winrate": 50.0, "low_sample": False},
        )

    def test_una_consulta_mas(self):
        esta = self._partida(*[(s, lado, True) for s in (A, B) for lado in ("Attack", "Defense")])
        self._partida((A, "Attack", True), (B, "Defense", True))
        rondas = [{"site": r.site, "my_side": r.my_side, "my_team_won": r.my_team_won} for r in esta.rounds.all()]
        with self.assertNumQueries(1):
            self.assertEqual(len(agg.sitios_de_partida(esta, rondas)["rows"]), 4)
