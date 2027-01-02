"""Winrate por mapa y sitio, separado por lado: el numero de `by_site`, partido en ataque y defensa."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player

SITIO_A = "B Church, B Arsenal Room"
SITIO_B = "2F Gym, 2F Bedroom"


class MapaYSitioTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def _rondas(self, cuantas, *, ganadas=0, site=SITIO_A, side="Attack", match=None):
        """`cuantas` rondas tuyas en `site`, de las que tu equipo gana las primeras `ganadas`."""
        for i in range(cuantas):
            rnd = make_round(match or self.match, self.numero, side=side, site=site, won=i < ganadas)
            self.numero += 1
            make_round_player(rnd)

    def _filas(self, data):
        return [
            (f["site"], f["side"], f["rounds"], f["rounds_won"], f["rounds_lost"], f["winrate"])
            for f in data["rows"]
        ]

    def test_una_fila_por_mapa_sitio_y_lado(self):
        self._rondas(3, ganadas=2)
        self._rondas(2, side="Defense")
        self._rondas(1, ganadas=1, site=SITIO_B)
        self.assertEqual(self._filas(agg.by_site_side()), [
            (SITIO_A, "Attack", 3, 2, 1, 66.7),
            (SITIO_A, "Defense", 2, 0, 2, 0.0),
            (SITIO_B, "Attack", 1, 1, 0, 100.0),
        ])

    def test_los_dos_lados_suman_la_fila_del_csv(self):
        self._rondas(3, ganadas=2)
        self._rondas(4, ganadas=1, side="Defense")
        filas = agg.by_site_side()["rows"]
        [del_csv] = agg.by_site()
        self.assertEqual(
            (sum(f["rounds"] for f in filas), sum(f["rounds_won"] for f in filas)),
            (del_csv["rounds"], del_csv["rounds_won"]),
        )
        self.assertEqual({f["map"] for f in filas}, {del_csv["map"]})

    def test_una_ronda_sin_ganador_cuenta_en_rondas_y_no_en_perdidas(self):
        self._rondas(1, ganadas=1)
        rnd = make_round(self.match, self.numero, site=SITIO_A, won=None)
        make_round_player(rnd, won=False)
        self.assertEqual(self._filas(agg.by_site_side()), [(SITIO_A, "Attack", 2, 1, 0, 100.0)])
        # el mismo winrate que el CSV
        self.assertEqual(agg.by_site()[0]["winrate"], 100.0)

    def test_sin_sitio_o_sin_lado_no_sale(self):
        self._rondas(1, site="")
        make_round_player(make_round(self.match, self.numero, side="", site=SITIO_A))
        self.assertEqual(agg.by_site_side()["rows"], [])

    def test_dos_versiones_del_mismo_mapa_no_se_mezclan(self):
        self._rondas(1, ganadas=1)
        otra = make_match(index=1, map_id=99)
        self._rondas(2, match=otra)
        filas = agg.by_site_side()["rows"]
        self.assertEqual([(f["map_id"], f["rounds"]) for f in filas], [(99, 2), (0, 1)])
        self.assertEqual(len({f["map"] for f in filas}), 2)

    def test_muestra_chica_en_el_borde(self):
        self._rondas(14)
        self._rondas(15, side="Defense")
        data = agg.by_site_side()
        self.assertEqual(data["min_rounds"], 15)
        self.assertEqual(
            {f["side"]: f["low_sample"] for f in data["rows"]}, {"Attack": True, "Defense": False}
        )

    def test_a_igual_rondas_ordena_por_mapa_sitio_y_lado(self):
        self._rondas(1, side="Defense")
        self._rondas(1)
        self._rondas(1, site=SITIO_B)
        # con el slug al final del abecedario: el orden que ve la persona es el del nombre
        bank = make_match(index=1, map_name="Bank")
        bank.map_slug = "zz-bank"
        bank.save()
        self._rondas(1, match=bank)
        self.assertEqual(
            [(f["map"], f["site"], f["side"]) for f in agg.by_site_side()["rows"]],
            [("Bank", SITIO_A, "Attack"), ("Club House", SITIO_B, "Attack"),
             ("Club House", SITIO_A, "Attack"), ("Club House", SITIO_A, "Defense")],
        )

    def test_los_filtros_globales_aplican(self):
        self._rondas(2)
        self._rondas(1, side="Defense")
        self._rondas(3, match=make_match(index=1, map_name="Bank"))
        self.assertEqual(
            self._filas(agg.by_site_side(side="Defense")), [(SITIO_A, "Defense", 1, 0, 1, 0.0)]
        )
        self.assertEqual(
            [(f["map"], f["rounds"]) for f in agg.by_site_side(map="bank")["rows"]], [("Bank", 3)]
        )

    def test_sin_rondas_da_lista_vacia(self):
        self.assertEqual(agg.by_site_side(), {"min_rounds": 15, "rows": []})

    def test_consultas_constantes(self):
        self._rondas(1)
        with self.assertNumQueries(1):
            agg.by_site_side()
        self._rondas(3, side="Defense")
        self._rondas(2, site=SITIO_B)
        with self.assertNumQueries(1):
            agg.by_site_side()

    def test_api_rounds_by_site(self):
        self._rondas(2, ganadas=1)
        self._rondas(1, side="Defense")
        respuesta = self.client.get("/api/rounds/by-site/", {"side": "Attack"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {"min_rounds": 15, "rows": [{
            "slug": "club-house", "map_id": 0, "map": "Club House", "site": SITIO_A, "side": "Attack",
            "rounds": 2, "rounds_won": 1, "rounds_lost": 1, "rounds_decided": 2, "winrate": 50.0,
            "low_sample": True,
        }]})
