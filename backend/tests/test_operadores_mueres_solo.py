"""Tests de "Mueres solo" por operador: muertes sin trade contra tus otros operadores del lado."""

from __future__ import annotations

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player


class MueresSoloTests(TestCase):
    def setUp(self):
        self.match = make_match(index=0)
        self.otro_mapa = make_match(map_name="Bank", index=1)
        self.numero = 0

    def _rondas(self, operador, *, vengadas=0, solas=0, vivas=0, side="Attack", match=None):
        """`vengadas` muertes con trade, `solas` sin trade y `vivas` rondas sobrevividas."""
        casos = [(True, True)] * vengadas + [(True, False)] * solas + [(False, False)] * vivas
        for murio, vengada in casos:
            rnd = make_round(match or self.match, self.numero, side=side, won=False)
            make_round_player(rnd, operator=operador, died=murio, was_traded=vengada)
            self.numero += 1

    def _fila(self, filas, operador, side="Attack"):
        return next(f for f in filas if f["operator"] == operador and f["side"] == side)

    def test_la_tasa_del_resto_es_la_de_tus_otros_operadores_del_lado(self):
        self._rondas("Ash", vengadas=1, solas=3)
        self._rondas("Sledge", vengadas=2)
        filas = agg.by_operator()
        ash = self._fila(filas, "Ash")
        sledge = self._fila(filas, "Sledge")
        self.assertEqual((ash["deaths"], ash["untraded_deaths"]), (4, 3))
        self.assertEqual(ash["untraded_death_pct"], 75.0)
        self.assertEqual(ash["rest_untraded_death_pct"], 0.0)
        self.assertEqual(ash["untraded_death_delta"], 75.0)
        self.assertEqual(sledge["untraded_death_pct"], 0.0)
        self.assertEqual(sledge["rest_untraded_death_pct"], 75.0)
        self.assertEqual(sledge["untraded_death_delta"], -75.0)

    def test_el_resto_pondera_por_muertes(self):
        # Thermite 1/1 y Zofia 0/3: el resto de Ash es 1 de 4 (25 %), no el
        # promedio de 100 % y 0 %.
        self._rondas("Ash", solas=1)
        self._rondas("Thermite", solas=1)
        self._rondas("Zofia", vengadas=3)
        ash = self._fila(agg.by_operator(), "Ash")
        self.assertEqual(ash["rest_untraded_death_pct"], 25.0)
        self.assertEqual(ash["untraded_death_delta"], 75.0)

    def test_un_operador_sin_muertes_queda_con_tasa_nula(self):
        self._rondas("Ash", vivas=3)
        self._rondas("Sledge", solas=2)
        filas = agg.by_operator()
        ash = self._fila(filas, "Ash")
        self.assertEqual(ash["deaths"], 0)
        self.assertIsNone(ash["untraded_death_pct"])
        self.assertIsNone(ash["untraded_death_delta"])
        self.assertEqual(ash["rest_untraded_death_pct"], 100.0)
        # Ash no aporta muertes: el resto de Sledge queda sin base.
        sledge = self._fila(filas, "Sledge")
        self.assertIsNone(sledge["rest_untraded_death_pct"])
        self.assertIsNone(sledge["untraded_death_delta"])

    def test_un_solo_operador_en_el_lado_deja_el_resto_nulo(self):
        self._rondas("Ash", vengadas=1, solas=1)
        ash = self._fila(agg.by_operator(), "Ash")
        self.assertEqual(ash["untraded_death_pct"], 50.0)
        self.assertIsNone(ash["rest_untraded_death_pct"])
        self.assertIsNone(ash["untraded_death_delta"])

    def test_el_resto_no_mezcla_lados(self):
        self._rondas("Ash", solas=2)
        self._rondas("Sledge", vengadas=2)
        self._rondas("Mute", solas=4, side="Defense")
        filas = agg.by_operator()
        self.assertEqual(self._fila(filas, "Ash")["rest_untraded_death_pct"], 0.0)
        self.assertIsNone(self._fila(filas, "Mute", "Defense")["rest_untraded_death_pct"])

    def test_el_resto_se_cuenta_antes_de_la_muestra_minima(self):
        self._rondas("Ash", vengadas=1, solas=3)
        self._rondas("Sledge", vengadas=2)
        filas = agg.by_operator(min_rounds=3)
        self.assertEqual([f["operator"] for f in filas], ["Ash"])
        self.assertEqual(filas[0]["rest_untraded_death_pct"], 0.0)
        self.assertEqual(filas[0]["untraded_death_delta"], 75.0)

    def test_los_filtros_globales_aplican(self):
        self._rondas("Ash", solas=2)
        self._rondas("Sledge", vengadas=2)
        self._rondas("Thermite", solas=5, match=self.otro_mapa)
        filas = agg.by_operator(map="club-house")
        self.assertEqual({f["operator"] for f in filas}, {"Ash", "Sledge"})
        self.assertEqual(self._fila(filas, "Ash")["rest_untraded_death_pct"], 0.0)

    def test_la_api_y_el_export_traen_las_columnas(self):
        self._rondas("Ash", vengadas=1, solas=3)
        self._rondas("Sledge", vengadas=2)
        fila = self._fila(self.client.get("/api/operators/").json()["operators"], "Ash")
        self.assertEqual(fila["untraded_death_pct"], 75.0)
        self.assertEqual(fila["untraded_death_delta"], 75.0)
        cabecera = (
            self.client.get("/api/export/?table=operators").content.decode("utf-8-sig").splitlines()[0]
        )
        for clave in ("untraded_deaths", "rest_untraded_death_pct", "untraded_death_delta"):
            self.assertIn(clave, cabecera)

    def test_no_suma_consultas(self):
        self._rondas("Ash", vengadas=1, solas=1)
        with CaptureQueriesContext(connection) as una:
            self.client.get("/api/operators/")
        self._rondas("Sledge", vengadas=2)
        self._rondas("Mute", solas=1, side="Defense")
        with CaptureQueriesContext(connection) as varias:
            self.client.get("/api/operators/")
        self.assertEqual(len(una), len(varias))
