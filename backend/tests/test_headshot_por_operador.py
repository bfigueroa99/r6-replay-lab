"""Headshots que recibes por operador rival: el numero de `headshot_deaths`, partido por quien te mato."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import ME, make_event, make_match, make_round, make_round_player

MATES = [f"mate{i}" for i in range(4)]
RIVALES = [f"rival{i}" for i in range(5)]


class HeadshotPorOperadorTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def _ronda(self, eventos, *, side="Attack", operadores=None):
        """Ronda 5v5 con tu fila; `eventos` es (actor, target, headshot), `operadores` el de cada rival."""
        rnd = make_round(self.match, self.numero, side=side)
        self.numero += 1
        rival_side = "Defense" if side == "Attack" else "Attack"
        make_round_player(rnd, kills=0)
        for nick in MATES:
            make_round_player(rnd, username=nick, is_me=False)
        for nick in RIVALES:
            make_round_player(
                rnd, username=nick, is_me=False, team_index=1, side=rival_side,
                operator=(operadores or {}).get(nick, "Sledge"),
            )
        for orden, (actor, target, headshot) in enumerate(eventos):
            make_event(rnd, orden, actor, target, headshot=headshot)
        return rnd

    def _muerte(self, operador, headshot, **kwargs):
        return self._ronda([("rival0", ME, headshot)], operadores={"rival0": operador}, **kwargs)

    def _filas(self, data):
        return [
            (f["operator"], f["deaths"], f["with_data"], f["headshots"], f["pct"])
            for f in data["operators"]
        ]

    def test_cuenta_por_operador_rival_sobre_las_muertes_con_dato(self):
        for headshot in (True, True, False):
            self._muerte("Ash", headshot)
        for headshot in (True, None):
            self._muerte("Thermite", headshot)
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual(
            self._filas(data), [("Ash", 3, 3, 2, 66.7), ("Thermite", 2, 1, 1, 100.0)]
        )
        self.assertEqual(data["min_deaths"], 1)

    def test_la_base_es_tu_total_de_muertes_por_headshot(self):
        self._muerte("Ash", True, side="Defense")
        self._muerte("Ash", None, side="Defense")
        self._muerte("Mira", False)
        # la de un companero no es tuya: ni en la base ni en las filas
        self._ronda([("rival0", "mate0", True)], operadores={"rival0": "Ash"})
        for filtros in ({}, {"side": "Defense"}):
            with self.subTest(filtros=filtros):
                self.assertEqual(
                    agg.headshot_deaths_by_operator(**filtros)["base"],
                    agg.headshot_deaths(**filtros)["me"]["total"],
                )
        self.assertEqual(agg.headshot_deaths_by_operator()["base"]["deaths"], 3)

    def test_la_diferencia_es_contra_tu_porcentaje_general(self):
        for headshot in (True, True, False):
            self._muerte("Ash", headshot)
        for _ in range(3):
            self._muerte("Mira", False)
        data = agg.headshot_deaths_by_operator()
        # 2 de 6 en general (33.3), no el promedio de los dos operadores
        self.assertEqual(data["base"]["pct"], 33.3)
        self.assertEqual(
            {f["operator"]: f["diff"] for f in data["operators"]}, {"Ash": 33.4, "Mira": -33.3}
        )

    def test_un_teamkill_y_una_baja_sin_autor_no_cuentan(self):
        self._ronda([("mate0", ME, True)])
        self._ronda([("", ME, True)])
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual(data["operators"], [])
        self.assertEqual(data["base"]["deaths"], 0)

    def test_operador_vacio_cuenta_en_la_base_y_no_sale_como_fila(self):
        self._muerte("", True)
        self._muerte("Ash", False)
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual(self._filas(data), [("Ash", 1, 1, 0, 0.0)])
        self.assertEqual(data["base"], {"deaths": 2, "with_data": 2, "headshots": 1, "pct": 50.0})
        self.assertEqual(data["operators"][0]["diff"], -50.0)

    def test_el_operador_es_el_de_esa_ronda(self):
        self._muerte("Ash", True)
        self._muerte("Thermite", False)
        self.assertEqual(
            self._filas(agg.headshot_deaths_by_operator(min_deaths=1)),
            [("Ash", 1, 1, 1, 100.0), ("Thermite", 1, 1, 0, 0.0)],
        )

    def test_dos_rivales_con_el_mismo_operador_en_rondas_distintas_suman_en_una_fila(self):
        self._ronda([("rival0", ME, True)], operadores={"rival0": "Ash"})
        self._ronda([("rival1", ME, False)], operadores={"rival1": "Ash"})
        self.assertEqual(
            self._filas(agg.headshot_deaths_by_operator(min_deaths=1)), [("Ash", 2, 2, 1, 50.0)]
        )

    def test_muestra_minima_en_el_borde(self):
        # 3 muertes, 2 con dato: el corte mira las que tienen dato
        for headshot in (True, False, None):
            self._muerte("Ash", headshot)
        self.assertEqual(len(agg.headshot_deaths_by_operator(min_deaths=2)["operators"]), 1)
        data = agg.headshot_deaths_by_operator(min_deaths=3)
        self.assertEqual(data["operators"], [])
        # la base no depende del corte
        self.assertEqual(data["base"]["with_data"], 2)

    def test_ordena_por_muertes_con_dato_despues_muertes_y_nombre(self):
        for operador, headshots in (
            ("Zofia", (True, False)), ("Ash", (True, False)), ("Mira", (True, False, None)),
            ("Ying", (True, False, False)),
        ):
            for headshot in headshots:
                self._muerte(operador, headshot)
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual([f["operator"] for f in data["operators"]], ["Ying", "Mira", "Ash", "Zofia"])

    def test_filtro_de_lado_aplica_sobre_tu_fila(self):
        self._muerte("Mira", True, side="Attack")
        self._muerte("Ash", False, side="Defense")
        data = agg.headshot_deaths_by_operator(min_deaths=1, side="Defense")
        self.assertEqual(self._filas(data), [("Ash", 1, 1, 0, 0.0)])

    def test_sin_muertes_no_rompe(self):
        vacia = {"deaths": 0, "with_data": 0, "headshots": 0, "pct": None}
        # sin jugador propio todavia
        self.assertEqual(
            agg.headshot_deaths_by_operator(), {"min_deaths": 3, "base": vacia, "operators": []}
        )
        self._ronda([])
        self.assertEqual(
            agg.headshot_deaths_by_operator(), {"min_deaths": 3, "base": vacia, "operators": []}
        )

    def test_consultas_constantes(self):
        self._muerte("Ash", True)
        with self.assertNumQueries(2):
            agg.headshot_deaths_by_operator()
        for operador in ("Ash", "Mira", "Thermite", "Sledge", ""):
            self._muerte(operador, False)
        with self.assertNumQueries(2):
            agg.headshot_deaths_by_operator()

    def test_api_duels_trae_headshot_operators_con_min_duels(self):
        self._muerte("Ash", True)
        con_uno = self.client.get("/api/duels/", {"min_duels": 1}).json()["headshot_operators"]
        self.assertEqual(self._filas(con_uno), [("Ash", 1, 1, 1, 100.0)])
        self.assertEqual(con_uno["operators"][0]["diff"], 0.0)
        por_defecto = self.client.get("/api/duels/").json()["headshot_operators"]
        self.assertEqual(por_defecto["operators"], [])
        self.assertEqual(por_defecto["min_deaths"], 3)
        self.assertEqual(por_defecto["base"]["deaths"], 1)

    def test_todas_las_muertes_sin_dato_dejan_la_base_sin_porcentaje(self):
        self._muerte("Ash", None)
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual(data["operators"], [])
        self.assertEqual(data["base"], {"deaths": 1, "with_data": 0, "headshots": 0, "pct": None})

    def test_un_rival_que_fue_companero_en_otra_ronda_solo_cuenta_como_rival(self):
        self._muerte("Ash", True)
        rnd = make_round(self.match, self.numero, side="Attack")
        make_round_player(rnd, kills=0)
        make_round_player(rnd, username="rival0", is_me=False, operator="Ash")
        make_event(rnd, 0, "rival0", ME, headshot=True)
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual(self._filas(data), [("Ash", 1, 1, 1, 100.0)])
        self.assertEqual(data["base"]["deaths"], 1)

    def test_una_muestra_minima_invalida_no_rompe_la_api(self):
        self._muerte("Ash", None)
        for valor in ("0", "-1", "foo", ""):
            with self.subTest(min_duels=valor):
                respuesta = self.client.get("/api/duels/", {"min_duels": valor})
                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(respuesta.json()["headshot_operators"]["operators"], [])

    def test_mas_muertes_sin_dato_no_adelantan_a_mas_muertes_con_dato(self):
        for headshot in (True, False):
            self._muerte("Mira", headshot)
        for headshot in (True, None, None):
            self._muerte("Ash", headshot)
        data = agg.headshot_deaths_by_operator(min_deaths=1)
        self.assertEqual([f["operator"] for f in data["operators"]], ["Mira", "Ash"])
