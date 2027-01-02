"""Tests del motor de insights: cada regla se dispara solo cuando corresponde."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.analytics.coach import _rondas_del_winrate, build_insights

from .factories import ME, make_event, make_match, make_round, make_round_player


def keys(payload: dict) -> set[str]:
    return {i["key"] for i in payload["insights"]}


def find(payload: dict, key: str) -> dict | None:
    for insight in payload["insights"]:
        if insight["key"] == key:
            return insight
    return None


def seed(rounds: int, *, index: int = 0, **player_kwargs):
    """Crea `rounds` rondas identicas y devuelve la partida."""
    won = player_kwargs.pop("won_round", True)
    side = player_kwargs.pop("side", "Attack")
    map_name = player_kwargs.pop("map_name", "Club House")
    match = make_match(map_name=map_name, index=index)
    for n in range(rounds):
        rnd = make_round(match, n, side=side, won=won)
        make_round_player(rnd, side=side, **player_kwargs)
    return match


class SampleSizeTests(TestCase):
    def test_menos_de_20_rondas_no_saca_conclusiones(self):
        seed(10)
        payload = build_insights()
        self.assertEqual(keys(payload), {"sin-datos"})

    def test_sin_datos_no_revienta(self):
        payload = build_insights()
        self.assertEqual(keys(payload), {"sin-datos"})
        self.assertEqual(payload["totals"]["rounds"], 0)


class OpeningDuelRuleTests(TestCase):
    def test_perder_las_aperturas_dispara_alerta(self):
        seed(24, opening_death=True, kills=0, died=True)
        insight = find(build_insights(), "duelos-apertura")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["severity"], "alta")
        self.assertEqual(insight["value"], 0.0)
        self.assertGreaterEqual(insight["sample"], 20)

    def test_ganarlas_sale_como_positivo(self):
        seed(24, opening_kill=True, kills=2, died=False)
        insight = find(build_insights(), "duelos-apertura-fuerte")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["severity"], "positivo")

    def test_sin_duelos_suficientes_no_opina(self):
        seed(24, opening_kill=False, opening_death=False)
        self.assertIsNone(find(build_insights(), "duelos-apertura"))


class TradeRuleTests(TestCase):
    def test_muertes_sin_trade(self):
        seed(40, died=True, was_traded=False, kills=1)
        insight = find(build_insights(), "muertes-sin-trade")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["value"], 100.0)

    def test_muertes_tradeadas_es_positivo(self):
        seed(40, died=True, was_traded=True, kills=1)
        insight = find(build_insights(), "muertes-tradeadas")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["severity"], "positivo")


class DeathTimingRuleTests(TestCase):
    def test_morir_temprano_en_ataque(self):
        seed(24, side="Attack", died=True, death_elapsed=20.0)
        insight = find(build_insights(), "muerte-temprana-ataque")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["value"], 20.0)

    def test_morir_tarde_no_alerta(self):
        seed(24, side="Attack", died=True, death_elapsed=150.0)
        self.assertIsNone(find(build_insights(), "muerte-temprana-ataque"))


class SideBalanceRuleTests(TestCase):
    def test_desbalance_entre_lados(self):
        match = make_match(index=0)
        for n in range(30):
            rnd = make_round(match, n, side="Attack", won=False)
            make_round_player(rnd, side="Attack")
        for n in range(30, 60):
            rnd = make_round(match, n, side="Defense", won=True)
            make_round_player(rnd, side="Defense")
        insight = find(build_insights(), "desbalance-lados")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["scope"], "ataque")

    def test_lados_parejos_no_alertan(self):
        match = make_match(index=0)
        for n in range(60):
            side = "Attack" if n % 2 == 0 else "Defense"
            rnd = make_round(match, n, side=side, won=n % 4 < 2)
            make_round_player(rnd, side=side)
        self.assertIsNone(find(build_insights(), "desbalance-lados"))


class AimRuleTests(TestCase):
    def test_pocos_headshots(self):
        seed(45, kills=1, headshots=0)
        insight = find(build_insights(), "headshots")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["value"], 0.0)

    def test_muchos_headshots_es_positivo(self):
        seed(45, kills=1, headshots=1)
        insight = find(build_insights(), "headshots-fuerte")
        self.assertIsNotNone(insight)


class ImpactRuleTests(TestCase):
    def test_kst_bajo(self):
        seed(45, kills=0, died=True, was_traded=False)
        insight = find(build_insights(), "kst")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["value"], 0.0)

    def test_sin_clutches(self):
        seed(45, kills=0, died=True, one_vx=0)
        self.assertIsNotNone(find(build_insights(), "sin-clutches"))


class MapRuleTests(TestCase):
    def setUp(self):
        # 18 rondas ganadas en Club House, 18 perdidas en Border
        good = make_match(map_name="Club House", index=0)
        for n in range(18):
            rnd = make_round(good, n, won=True)
            make_round_player(rnd)
        bad = make_match(map_name="Border", index=1)
        for n in range(18):
            rnd = make_round(bad, n, won=False)
            make_round_player(rnd)

    def test_detecta_el_peor_mapa(self):
        insight = find(build_insights(), "mapa-debil")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["scope"], "Border")

    def test_detecta_el_mejor_mapa(self):
        insight = find(build_insights(), "mapa-fuerte")
        self.assertIsNotNone(insight)
        self.assertEqual(insight["scope"], "Club House")

    def test_filtro_por_mapa_deja_un_solo_mapa_y_no_compara(self):
        payload = build_insights(map="border")
        self.assertIsNone(find(payload, "mapa-debil"))


class VersionDeMapaRuleTests(TestCase):
    def test_la_senal_de_peor_mapa_nombra_la_version(self):
        # el mismo Consulate: la version vieja ganada y el rework perdido
        viejo = make_match(map_name="Consulate", map_id=2609221242, index=0)
        for n in range(18):
            make_round_player(make_round(viejo, n, won=True))
        nuevo = make_match(map_name="Consulate", map_id=418126004176, index=1)
        for n in range(18):
            make_round_player(make_round(nuevo, n, won=False))
        payload = build_insights()
        self.assertEqual(find(payload, "mapa-debil")["scope"], "Consulate (Y10)")
        self.assertEqual(find(payload, "mapa-fuerte")["scope"], "Consulate (Y7)")


class OperatorRuleTests(TestCase):
    def setUp(self):
        good = make_match(index=0)
        for n in range(15):
            rnd = make_round(good, n, won=True)
            make_round_player(rnd, operator="Ela", kills=2)
        bad = make_match(index=1)
        for n in range(15):
            rnd = make_round(bad, n, won=False)
            make_round_player(rnd, operator="Kaid", kills=0)

    def test_operador_debil_y_fuerte(self):
        payload = build_insights()
        weak = find(payload, "operador-debil")
        strong = find(payload, "operador-fuerte")
        self.assertEqual(weak["scope"], "Kaid")
        self.assertEqual(strong["scope"], "Ela")


class OrderingTests(TestCase):
    def test_los_positivos_van_al_final(self):
        seed(45, kills=1, headshots=1, died=True, was_traded=False, opening_death=True)
        insights = build_insights()["insights"]
        order = {"alta": 0, "media": 1, "baja": 2, "positivo": 3}
        severities = [i["severity"] for i in insights]
        self.assertEqual(severities, sorted(severities, key=lambda s: order[s]))
        self.assertIn("alta", severities)
        self.assertEqual(severities[-1], "positivo")

    def test_todo_insight_trae_accion(self):
        seed(45, kills=1, died=True)
        for insight in build_insights()["insights"]:
            self.assertTrue(insight["action"], insight["key"])
            self.assertTrue(insight["title"], insight["key"])


class EnlaceDeLasSenalesTests(TestCase):
    """Cada señal trae los filtros que la definen y a que pagina abrirlos."""

    def _mapas(self):
        good = make_match(map_name="Club House", index=0)
        for n in range(18):
            make_round_player(make_round(good, n, won=True))
        bad = make_match(map_name="Border", index=1)
        for n in range(18):
            make_round_player(make_round(bad, n, won=False))

    def test_la_senal_de_mapa_trae_el_slug(self):
        self._mapas()
        payload = build_insights()
        debil = find(payload, "mapa-debil")
        self.assertEqual((debil["filters"], debil["target"]), ({"map": "border"}, "/"))
        self.assertEqual(find(payload, "mapa-fuerte")["filters"], {"map": "club-house"})

    def test_la_senal_de_operador_trae_operador_y_lado(self):
        good = make_match(index=0)
        for n in range(15):
            make_round_player(make_round(good, n, won=True), operator="Ela", kills=2)
        bad = make_match(index=1)
        for n in range(15):
            rnd = make_round(bad, n, side="Defense", won=False)
            make_round_player(rnd, side="Defense", operator="Kaid", kills=0)
        payload = build_insights()
        self.assertEqual(find(payload, "operador-debil")["filters"],
                         {"operator": "Kaid", "side": "Defense"})
        self.assertEqual(find(payload, "operador-fuerte")["filters"],
                         {"operator": "Ela", "side": "Attack"})

    def test_la_senal_de_sitio_trae_mapa_y_sitio(self):
        match = make_match(map_name="Border", index=0)
        for n in range(10):
            make_round_player(make_round(match, n, site="1F Armory", won=False))
        for n in range(10, 40):
            make_round_player(make_round(match, n, site="2F Workshop", won=True))
        insight = find(build_insights(), "sitio-debil")
        self.assertEqual(insight["filters"], {"map": "border", "site": "1F Armory"})

    def test_el_desbalance_de_lados_filtra_el_lado_flojo(self):
        match = make_match(index=0)
        for n in range(30):
            make_round_player(make_round(match, n, side="Attack", won=True), side="Attack")
        for n in range(30, 60):
            make_round_player(make_round(match, n, side="Defense", won=False), side="Defense")
        insight = find(build_insights(), "desbalance-lados")
        self.assertEqual((insight["filters"], insight["target"]), ({"side": "Defense"}, "/"))

    def test_una_senal_general_no_trae_filtros(self):
        seed(45, kills=0, died=True, was_traded=False)
        insight = find(build_insights(), "kst")
        self.assertEqual((insight["filters"], insight["target"]), ({}, "/"))
        sin_datos = find(build_insights(map="nope"), "sin-datos")
        self.assertEqual((sin_datos["filters"], sin_datos["target"]), ({}, "/"))

    def test_todas_las_senales_traen_filters_y_target(self):
        self._mapas()
        seed(45, index=2, kills=1, died=True, was_traded=False, opening_death=True,
             side="Defense")
        insights = build_insights()["insights"]
        self.assertGreater(len(insights), 4)
        for insight in insights:
            self.assertIn(insight["target"], ("/", "/duelos"), insight["key"])
            self.assertTrue(set(insight["filters"]) <= set(agg.FILTER_KEYS), insight["key"])
            if "side" in insight["filters"]:
                self.assertIn(insight["filters"]["side"], ("Attack", "Defense"), insight["key"])
        lados = {i["key"]: i["filters"] for i in insights if i["key"].endswith("-defensa")}
        self.assertTrue(lados)
        self.assertTrue(all(f == {"side": "Defense"} for f in lados.values()), lados)

    def test_la_senal_de_spawn_abre_el_mapa_en_ataque(self):
        for indice, (spawn, ganadas) in enumerate((("Warehouse", 8), ("Construction Site", 8),
                                                   ("Yard", 0))):
            match = make_match(map_name="Border", index=indice)
            for n in range(10):
                rnd = make_round(match, n, won=n < ganadas)
                make_round_player(rnd, spawn=spawn)
        insight = find(build_insights(), "spawn-debil")
        self.assertEqual(insight["filters"], {"map": "border", "side": "Attack"})

    def test_con_mapa_en_la_barra_la_senal_no_lo_pisa(self):
        match = make_match(map_name="Border", index=0)
        for n in range(10):
            make_round_player(make_round(match, n, site="1F Armory", won=False))
        for n in range(10, 40):
            make_round_player(make_round(match, n, site="2F Workshop", won=True))
        insight = find(build_insights(map=str(match.map_id)), "sitio-debil")
        self.assertEqual(insight["filters"], {"site": "1F Armory"})

    def test_las_senales_de_rival_van_a_duelos(self):
        match = make_match(index=0, my_score=4, opponent_score=4)
        for n in range(11):
            rnd = make_round(match, n)
            make_round_player(rnd)
            make_round_player(rnd, username="rival", is_me=False, team_index=1,
                              operator="Thorn")
            if n < 10:
                make_event(rnd, 0, "rival", ME)
            else:
                make_event(rnd, 0, ME, "rival")
        otro = make_match(index=1)
        for i in range(60):
            rnd = make_round(otro, i)
            make_round_player(rnd)
            make_round_player(rnd, username=f"r{i}", is_me=False, team_index=1, operator="Ash")
            make_event(rnd, 0, *((f"r{i}", ME) if i % 2 else (ME, f"r{i}")))
        payload = build_insights()
        for key in ("operador-rival", "nemesis"):
            insight = find(payload, key)
            self.assertEqual((insight["filters"], insight["target"]), ({}, "/duelos"), key)


class RondasSinGanadorTests(TestCase):
    """Una ronda sin ganador no entra al winrate (ficha 191): un lado de la
    comparacion sin ninguna con ganador no es un 0 %."""

    def _partida(self, resultados, *, index: int, map_name: str = "Club House", side: str = "Attack"):
        match = make_match(map_name=map_name, index=index)
        for n, won in enumerate(resultados):
            make_round_player(make_round(match, n, side=side, won=won), side=side, won=bool(won))

    def test_sin_rondas_con_ganador_no_hay_senal_de_rondas_ni_de_sesion_ni_de_forma(self):
        # dos partidas ganadas y cinco sin ganador, en la misma sesion
        for i in range(2):
            self._partida([True] * 16, index=i)
        for i in range(2, 7):
            self._partida([None] * 8, index=i)
        self.assertFalse(keys(build_insights()) & {"bajon", "fatiga-sesion"})

    def test_sin_rondas_finales_con_ganador_no_hay_senal_de_rondas_finales(self):
        for i in range(8):
            self._partida([True] * 6 + [None] * 2, index=i)
        self.assertNotIn("rondas-finales", keys(build_insights()))

    def test_las_senales_de_rondas_de_sesion_y_de_forma_dividen_por_las_que_tienen_ganador(self):
        # las tardias van 2 de 4 con ganador: 50 % y no el 25 % de contar las otras cuatro
        for i in range(2):
            self._partida([True] * 16, index=i)
        for i in range(2, 7):
            self._partida([True, False, None, None, True, False, None, None], index=i)
        payload = build_insights()
        fatiga = find(payload, "fatiga-sesion")
        self.assertEqual(fatiga["value"], 50.0)
        # el texto dice de cuantas sale el 50 %; la muestra sigue siendo lo jugado
        self.assertIn("100% de rondas ganadas sobre 32 rondas.", fatiga["detail"])
        self.assertIn("50% sobre 20 rondas con ganador.", fatiga["detail"])
        self.assertEqual(fatiga["sample"], 40)
        self.assertEqual(find(payload, "bajon")["value"], 50.0)

    def test_las_rondas_finales_dicen_cuantas_tienen_ganador(self):
        for i in range(10):
            self._partida([True] * 6 + [False, None], index=i)
        insight = find(build_insights(), "rondas-finales")
        self.assertIn("0% (10 rondas con ganador).", insight["detail"])
        self.assertEqual(insight["sample"], 20)

    def test_las_senales_por_fila_dicen_cuantas_rondas_tienen_ganador(self):
        """Mapa, sitio, operador y spawn: las rondas del texto son las del porcentaje."""
        def jugar(mapa, resultados, index, operador, spawn):
            match = make_match(map_name=mapa, index=index)
            for n, won in enumerate(resultados):
                rnd = make_round(match, n, side="Attack", won=won, site=f"Sitio {mapa}")
                make_round_player(
                    rnd, side="Attack", won=bool(won), operator=operador, spawn=spawn
                )

        jugar("Bank", [True] * 20 + [None] * 4, 0, "Ace", "Norte")
        jugar("Border", [False] * 14 + [None] * 6, 1, "Ash", "Sur")
        jugar("Coastline", [True, False] * 10, 2, "Iana", "Este")
        payload = build_insights()
        for clave, texto in (
            ("mapa-fuerte", "20 rondas con ganador, "),
            ("sitio-debil", "14 rondas con ganador en ese sitio, "),
            ("operador-debil", "14 rondas con ganador · 0% ganadas"),
            ("spawn-debil", "14 rondas con ganador desde ese spawn."),
        ):
            with self.subTest(clave):
                self.assertIn(texto, find(payload, clave)["detail"])
        # la muestra sigue siendo lo jugado
        self.assertEqual(find(payload, "sitio-debil")["sample"], 20)

    def test_con_una_sola_ronda_con_ganador_va_en_singular(self):
        self.assertEqual(
            _rondas_del_winrate({"rounds": 9, "rounds_decided": 1}), "1 ronda con ganador"
        )
        self.assertEqual(
            _rondas_del_winrate({"rounds": 9, "rounds_decided": 2}), "2 rondas con ganador"
        )
        self.assertEqual(_rondas_del_winrate({"rounds": 9, "rounds_decided": 9}), "9 rondas")

    def test_un_mapa_sin_ganador_en_un_lado_no_dice_cero(self):
        self._partida([True] * 20, index=0, map_name="Bank")
        self._partida([False] * 20, index=1, map_name="Border")
        self._partida([None] * 5, index=2, map_name="Border", side="Defense")
        insight = find(build_insights(), "mapa-debil")
        self.assertIn("Ataque 0% · defensa —.", insight["detail"])

    def test_aperturas_sin_ganador_no_dicen_cero_victorias(self):
        match = make_match()
        for n in range(24):
            make_round_player(make_round(match, n, won=None), won=False, opening_death=True)
        insight = find(build_insights(), "duelos-apertura")
        self.assertEqual(insight["detail"], "Ganaste 0 de 24 primeros duelos.")
