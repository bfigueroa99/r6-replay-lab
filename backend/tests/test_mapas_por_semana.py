"""Que mapas te tocan: partidas por mapa en las ultimas semanas en que jugaste."""

from __future__ import annotations

from datetime import datetime, timedelta

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player

LUNES = datetime(2026, 9, 7, 20, 0)


class MapasPorSemanaTests(TestCase):
    def setUp(self):
        self.indice = 0

    def _partida(self, cuando, mapa="Bank", *, won=True, **extra):
        match = make_match(map_name=mapa, played_at=cuando, index=self.indice, **extra)
        self.indice += 1
        if won is not True:
            # la fabrica lo deduce del marcador
            match.won = won
            match.save()
        return match

    def _semanas(self, data):
        return [(s["start"], s["matches"]) for s in data["weeks"]]

    def _mapas(self, data):
        return [(m["map"], m["weeks"], m["matches"]) for m in data["maps"]]

    def test_cuenta_por_mapa_y_semana(self):
        self._partida(LUNES)
        self._partida(LUNES + timedelta(days=2))
        self._partida(LUNES + timedelta(days=1), "Villa")
        self._partida(LUNES + timedelta(days=7), "Villa")
        self._partida(LUNES + timedelta(days=14))
        data = agg.maps_by_week()
        self.assertEqual(
            self._semanas(data), [("2026-09-07", 3), ("2026-09-14", 1), ("2026-09-21", 1)]
        )
        self.assertEqual(self._mapas(data), [("Bank", [2, 0, 1], 3), ("Villa", [1, 1, 0], 2)])

    def test_a_igual_partidas_ordena_por_nombre(self):
        # con el slug al reves del nombre: la consulta agrupa por slug
        for mapa, slug in (("Villa", "aa"), ("Bank", "zz")):
            match = self._partida(LUNES, mapa)
            match.map_slug = slug
            match.save()
        self.assertEqual([m["map"] for m in agg.maps_by_week()["maps"]], ["Bank", "Villa"])

    def test_domingo_a_la_noche_y_lunes_son_semanas_distintas(self):
        self._partida(datetime(2026, 1, 4, 23, 59))
        self._partida(datetime(2026, 1, 5, 0, 0))
        self.assertEqual(
            self._semanas(agg.maps_by_week()), [("2025-12-29", 1), ("2026-01-05", 1)]
        )

    def test_un_lunes_a_las_cero_horas_entra_en_la_semana_mas_vieja(self):
        # justo en el corte de la ventana
        self._partida(datetime(2026, 9, 7, 0, 0))
        self.assertEqual(self._semanas(agg.maps_by_week()), [("2026-09-07", 1)])

    def test_solo_las_ocho_semanas_mas_recientes_con_partidas(self):
        # diez semanas jugadas, con un hueco entre la quinta y la sexta
        jugadas = [0, 1, 2, 3, 4, 7, 8, 9, 10, 11]
        for semana in jugadas:
            self._partida(LUNES + timedelta(weeks=semana))
        data = agg.maps_by_week()
        self.assertEqual(
            [s["start"] for s in data["weeks"]],
            [(LUNES + timedelta(weeks=s)).date().isoformat() for s in jugadas[2:]],
        )
        self.assertEqual(self._mapas(data), [("Bank", [1] * 8, 8)])

    def test_se_cuenta_desde_la_ultima_partida_y_no_desde_hoy(self):
        self._partida(datetime(2024, 3, 6, 21, 0))
        self.assertEqual(self._semanas(agg.maps_by_week()), [("2024-03-04", 1)])

    def test_una_partida_sin_resultado_cuenta_y_no_entra_al_winrate(self):
        self._partida(LUNES)
        self._partida(LUNES, won=False)
        self._partida(LUNES, won=None)
        self._partida(LUNES, "Villa", won=None)
        campos = ("map", "matches", "decided", "wins", "winrate")
        self.assertEqual(
            [tuple(m[c] for c in campos) for m in agg.maps_by_week()["maps"]],
            [("Bank", 3, 2, 1, 50.0), ("Villa", 1, 0, 0, None)],
        )

    def test_el_winrate_junta_las_semanas_y_no_promedia(self):
        for _ in range(3):
            self._partida(LUNES)
        self._partida(LUNES + timedelta(weeks=1), won=False)
        self.assertEqual(agg.maps_by_week()["maps"][0]["winrate"], 75.0)

    def test_dos_versiones_del_mismo_mapa_no_se_mezclan(self):
        # Consulate de Y7 y Consulate rehecho en Y10
        self._partida(LUNES, "Consulate", map_id=2609221242)
        self._partida(LUNES, "Consulate", map_id=418126004176)
        self._partida(LUNES, "Consulate", map_id=418126004176)
        self.assertEqual(
            self._mapas(agg.maps_by_week()),
            [("Consulate (Y10)", [2], 2), ("Consulate (Y7)", [1], 1)],
        )

    def test_un_nombre_viejo_no_parte_la_fila(self):
        self._partida(LUNES)
        match = self._partida(LUNES)
        match.map_name = "BANK"
        match.save()
        [mapa] = agg.maps_by_week()["maps"]
        self.assertEqual((mapa["weeks"], mapa["matches"]), ([2], 2))

    def test_el_tipo_de_partida_filtra_y_corre_la_ventana(self):
        self._partida(LUNES)
        self._partida(LUNES + timedelta(weeks=20), match_type="Unranked")
        for semana in range(8):
            self._partida(LUNES + timedelta(weeks=30 + semana), match_type="Unranked")
        self.assertEqual(self._semanas(agg.maps_by_week(match_type="Ranked")), [("2026-09-07", 1)])
        self.assertNotIn("2026-09-07", dict(self._semanas(agg.maps_by_week())))

    def test_el_lado_el_operador_y_el_sitio_se_ignoran(self):
        make_round_player(make_round(self._partida(LUNES), 0, side="Attack"))
        self._partida(LUNES, "Villa")
        self.assertEqual(
            agg.maps_by_week(side="Defense", operator="Ash", site="Otro"), agg.maps_by_week()
        )

    def test_una_partida_excluida_no_cuenta(self):
        self._partida(LUNES)
        self._partida(LUNES + timedelta(weeks=1), "Villa", excluded=True)
        data = agg.maps_by_week()
        self.assertEqual(self._semanas(data), [("2026-09-07", 1)])
        self.assertEqual(self._mapas(data), [("Bank", [1], 1)])

    def test_sin_partidas_da_listas_vacias(self):
        with self.assertNumQueries(1):
            self.assertEqual(agg.maps_by_week(), {"weeks": [], "maps": []})

    def test_consultas_constantes(self):
        self._partida(LUNES)
        with self.assertNumQueries(3):
            agg.maps_by_week()
        for i in range(11):
            self._partida(LUNES + timedelta(weeks=i), ("Villa", "Bank", "Oregon")[i % 3])
        with self.assertNumQueries(3):
            agg.maps_by_week()

    def test_api_maps_weekly(self):
        self._partida(LUNES)
        respuesta = self.client.get("/api/maps/weekly/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {
            "weeks": [{"start": "2026-09-07", "matches": 1}],
            "maps": [{
                "slug": "bank", "map_id": 0, "map": "Bank", "weeks": [1],
                "matches": 1, "decided": 1, "wins": 1, "winrate": 100.0,
            }],
        })
        self.assertEqual(self.client.get("/api/maps/weekly/?until=foo").status_code, 200)
