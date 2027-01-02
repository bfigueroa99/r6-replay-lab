"""Tests de las agregaciones que alimentan la API."""

from __future__ import annotations

from datetime import datetime

from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.models import Player, RoundPlayer

from .factories import make_match, make_round, make_round_player


class DeriveTests(TestCase):
    def test_porcentajes_y_ratios(self):
        row = agg.derive(
            {
                "rounds": 10,
                "rounds_won": 6,
                "rounds_decided": 8,
                "kills_sum": 8,
                "deaths": 4,
                "headshots_sum": 4,
                "survived_rounds": 6,
                "opening_kills": 3,
                "opening_deaths": 1,
                "trade_kills_sum": 2,
                "traded_deaths": 2,
                "untraded_deaths": 2,
                "kst_rounds": 9,
                "clutch_rounds": 1,
                "multikill_rounds": 2,
                "won_after_opening_kill": 2,
                "won_after_opening_death": 0,
                "opening_kills_decided": 2,
                "opening_deaths_decided": 1,
                "avg_death_elapsed": 61.234,
            }
        )
        # sobre las 8 con ganador; lo demas, sobre las 10
        self.assertEqual(row["winrate"], 75.0)
        self.assertEqual(row["kd"], 2.0)
        self.assertEqual(row["kpr"], 0.8)
        self.assertEqual(row["hs_pct"], 50.0)
        self.assertEqual(row["survival_pct"], 60.0)
        self.assertEqual(row["opening_duels"], 4)
        self.assertEqual(row["opening_winrate"], 75.0)
        self.assertEqual(row["untraded_death_pct"], 50.0)
        self.assertEqual(row["kst_pct"], 90.0)
        self.assertEqual(row["winrate_after_opening_kill"], 100.0)
        self.assertEqual(row["winrate_after_opening_death"], 0.0)
        self.assertEqual(row["avg_death_elapsed"], 61.2)

    def test_division_por_cero_devuelve_none(self):
        row = agg.derive({"rounds": 0, "deaths": 0, "kills_sum": 0})
        self.assertIsNone(row["winrate"])
        self.assertIsNone(row["kd"])
        self.assertIsNone(row["hs_pct"])


class QuerysetTests(TestCase):
    def setUp(self):
        # 4 rondas de ataque ganadas, 2 de defensa perdidas
        self.match = make_match(map_name="Border", index=0, my_score=4, opponent_score=2)
        for n in range(4):
            rnd = make_round(self.match, n, side="Attack", won=True, site="1F Bathroom, 1F Tellers")
            make_round_player(rnd, kills=2, died=False, headshots=1, operator="Zofia")
        for n in range(4, 6):
            rnd = make_round(self.match, n, side="Defense", won=False, site="2F Armory, 2F Archives")
            make_round_player(rnd, kills=0, died=True, operator="Mute", was_traded=False)

    def test_solo_cuenta_mis_rondas(self):
        other = make_round(self.match, 9, side="Attack", won=True)
        make_round_player(other, username="alguien", is_me=False, kills=5)
        self.assertEqual(agg.base_queryset().count(), 6)

    def test_totales(self):
        row = agg.totals(agg.base_queryset())
        self.assertEqual(row["rounds"], 6)
        self.assertEqual(row["rounds_won"], 4)
        self.assertEqual(row["winrate"], 66.7)
        self.assertEqual(row["kills"], 8)
        self.assertEqual(row["deaths"], 2)
        self.assertEqual(row["kd"], 4.0)
        self.assertEqual(row["survival_pct"], 66.7)
        self.assertEqual(row["matches"], 1)

    def test_totales_en_una_sola_consulta(self):
        # Cada tramo de Tendencias (hora, dia, marcador, ronda anterior...) es
        # un totals(). Contar las partidas en una consulta aparte volvia a
        # recorrer las mismas filas: con 870 partidas era un tercio del tiempo
        # de /api/trends/.
        otra = make_match(map_name="Bank", index=1)
        for n in range(3):
            make_round_player(make_round(otra, n, side="Attack", won=True), kills=1)
        with self.assertNumQueries(1):
            row = agg.totals(agg.base_queryset(), baseline=1.0)
        self.assertEqual((row["rounds"], row["matches"]), (9, 2))
        # las partidas se cuentan una vez aunque tengan varias rondas en el corte
        with self.assertNumQueries(1):
            row = agg.totals(agg.base_queryset(side="Attack"), baseline=1.0)
        self.assertEqual((row["rounds"], row["matches"]), (7, 2))

    def test_filtro_por_lado(self):
        self.assertEqual(agg.base_queryset(side="Defense").count(), 2)
        self.assertEqual(agg.totals(agg.base_queryset(side="Defense"))["winrate"], 0.0)

    def test_filtro_por_mapa_y_operador(self):
        self.assertEqual(agg.base_queryset(map="border").count(), 6)
        self.assertEqual(agg.base_queryset(map="villa").count(), 0)
        self.assertEqual(agg.base_queryset(operator="Mute").count(), 2)

    def test_agrupado_por_mapa_incluye_lados(self):
        rows = agg.by_map(min_rounds=1)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["map"], "Border")
        self.assertEqual(row["attack_rounds"], 4)
        self.assertEqual(row["attack_winrate"], 100.0)
        self.assertEqual(row["defense_winrate"], 0.0)

    def test_agrupado_por_sitio(self):
        rows = {r["site"]: r for r in agg.by_site(min_rounds=1)}
        self.assertEqual(rows["1F Bathroom, 1F Tellers"]["winrate"], 100.0)
        self.assertEqual(rows["2F Armory, 2F Archives"]["winrate"], 0.0)

    def test_participacion_en_aperturas_por_operador(self):
        # el denominador son las rondas jugadas, tambien las dos sin apertura tuya
        for n, apertura in enumerate(({"opening_kill": True}, {"opening_death": True}, {}, {})):
            rnd = make_round(self.match, 20 + n, side="Attack")
            make_round_player(rnd, operator="Ash", **apertura)
        filas = {r["operator"]: r for r in agg.by_operator(min_rounds=1)}
        ash = filas["Ash"]
        self.assertEqual((ash["rounds"], ash["opening_duels"], ash["opening_kills"]), (4, 2, 1))
        self.assertEqual(ash["opening_duel_rate"], 50.0)
        self.assertEqual(ash["opening_winrate"], 50.0)
        # cuatro rondas sin meterse: 0 % de participacion, y nada que ganar
        self.assertEqual((filas["Zofia"]["opening_duel_rate"], filas["Zofia"]["opening_winrate"]), (0.0, None))

    def test_muestra_minima_filtra(self):
        self.assertEqual(agg.by_site(min_rounds=5), [])

    def test_spawn_solo_ataque(self):
        rows = agg.by_spawn(min_rounds=1)
        self.assertEqual(sum(r["rounds"] for r in rows), 4)

    def test_salud_de_datos(self):
        health = agg.data_health()
        self.assertEqual(health["rounds"], 6)
        self.assertFalse(health["assists_available"])

    def test_una_ronda_sin_ganador_no_infiere_su_condicion(self):
        """La nota del Inicio cuenta condiciones inferidas: sin ganador no hay ninguna."""
        match = make_match(map_name="Villa", index=1)
        for n, won in enumerate((True, None)):
            rnd = make_round(match, n, won=won)
            rnd.win_condition_certain = False
            rnd.save(update_fields=["win_condition_certain"])
            make_round_player(rnd, won=bool(won))
        self.assertEqual(agg.data_health(map="villa")["rounds_uncertain_win_condition"], 1)

    def test_salud_de_datos_respeta_los_filtros(self):
        """Rondas y partidas tienen que hablar de la misma muestra."""
        otra = make_match(map_name="Villa", index=1)
        make_round_player(make_round(otra, 0))
        self.assertEqual(agg.data_health()["matches"], 2)
        filtrada = agg.data_health(map="villa")
        self.assertEqual(filtrada["matches"], 1)
        self.assertEqual(filtrada["rounds"], 1)


class TrendTests(TestCase):
    def setUp(self):
        for i in range(3):
            match = make_match(index=i, my_score=4, opponent_score=1)
            for n in range(3):
                rnd = make_round(match, n, won=(i > 0))
                make_round_player(rnd, kills=i)

    def test_serie_por_partida_va_en_orden(self):
        rows = agg.trend_by_match()
        self.assertEqual(len(rows), 3)
        self.assertLess(rows[0]["played_at"], rows[-1]["played_at"])

    def test_serie_por_dia(self):
        rows = agg.trend_by_day()
        self.assertTrue(rows)
        self.assertEqual(sum(r["rounds"] for r in rows), 9)

    def test_forma_reciente(self):
        rows = agg.recent_form(limit=2)
        self.assertEqual(len(rows), 2)
        self.assertIn(rows[0]["result"], ("victoria", "derrota", "empate"))


class TendenciaPorPartidaTests(TestCase):
    """La ventana de `trend_by_match`: las rondas de tus ultimas partidas juntas."""

    CIFRAS = ("rounds", "winrate", "kst_pct", "kpr", "rating")

    def partida(self, index: int, rondas: int = 1, *, won: bool = True, side: str = "Attack",
                excluded: bool = False, **mia):
        match = make_match(index=index, excluded=excluded)
        for n in range(rondas):
            make_round_player(make_round(match, n, won=won, side=side), **mia)
        return match

    def test_junta_las_rondas_y_no_promedia_las_partidas(self):
        self.partida(0, 4, won=True, kills=3, died=False)
        self.partida(1, 12, won=False, kills=0, died=True)
        ultima = agg.trend_by_match(ventana=2)[-1]["trend"]
        # el promedio de las dos partidas daria 50% y 1.5
        self.assertEqual((ultima["rounds"], ultima["winrate"], ultima["kpr"]), (16, 25.0, 0.75))
        juntas = agg.totals(agg.base_queryset())
        self.assertEqual(ultima, {clave: juntas[clave] for clave in self.CIFRAS})

    def test_sin_diez_partidas_no_hay_tendencia(self):
        for i in range(9):
            self.partida(i)
        ventana = agg.VENTANA_TENDENCIA
        self.assertEqual([f["trend"] for f in agg.trend_by_match(ventana=ventana)], [None] * 9)
        self.partida(9)
        filas = agg.trend_by_match(ventana=ventana)
        self.assertEqual([f["trend"] for f in filas[:9]], [None] * 9)
        self.assertEqual(filas[9]["trend"]["rounds"], 10)

    def test_la_ventana_usa_partidas_anteriores_al_limite(self):
        for i in range(12):
            self.partida(i, i + 1)
        filas = agg.trend_by_match(limit=2, ventana=10)
        self.assertEqual([f["rounds"] for f in filas], [11, 12])
        self.assertEqual([f["trend"]["rounds"] for f in filas], [sum(range(2, 12)), sum(range(3, 13))])

    def test_a_igual_fecha_ordena_por_id(self):
        misma_hora = datetime(2026, 9, 5, 21, 0)
        ids = []
        for i in range(3):
            match = make_match(index=i, played_at=misma_hora)
            make_round_player(make_round(match, 0))
            ids.append(match.id)
        self.assertEqual([f["match_id"] for f in agg.trend_by_match()], ids)
        self.assertEqual([f["match_id"] for f in agg.trend_by_match(limit=2)], ids[1:])

    def test_los_filtros_aplican_a_la_ventana(self):
        self.partida(0, 2, side="Attack", won=True)
        self.partida(1, 5, side="Defense", won=False)
        self.partida(2, 3, side="Attack", won=True)
        ultima = agg.trend_by_match(ventana=2, side="Attack")[-1]["trend"]
        self.assertEqual((ultima["rounds"], ultima["winrate"]), (5, 100.0))

    def test_excluida_no_entra_en_ninguna_ventana(self):
        self.partida(0, 2)
        self.partida(1, 5, won=False, excluded=True)
        self.partida(2, 3)
        filas = agg.trend_by_match(ventana=2)
        self.assertEqual([f["trend"] and f["trend"]["rounds"] for f in filas], [None, 5])

    def test_consultas_constantes(self):
        for total in (10, 30):
            for i in range(RoundPlayer.objects.count(), total):
                self.partida(i)
            with self.subTest(partidas=total), self.assertNumQueries(3):
                agg.trend_by_match(ventana=10)

    def test_sin_ventana_la_fila_no_cambia(self):
        # el Coach y el CSV «por-partida» llaman sin ventana: ni la clave ni partidas de mas
        for i in range(12):
            self.partida(i)
        sin, con = agg.trend_by_match(limit=2), agg.trend_by_match(limit=2, ventana=10)
        self.assertEqual(len(sin), 2)
        self.assertNotIn("trend", sin[0])
        self.assertEqual(sin, [{k: v for k, v in f.items() if k != "trend"} for f in con])

    def test_la_api_dice_la_ventana(self):
        for i in range(10):
            self.partida(i)
        data = self.client.get("/api/trends/?limit=1").json()
        self.assertEqual(data["match_window"], 10)
        self.assertEqual(set(data["by_match"][0]["trend"]), set(self.CIFRAS))


class SynergyTests(TestCase):
    def setUp(self):
        match = make_match(index=0)
        for n in range(4):
            rnd = make_round(match, n, won=n < 3)
            make_round_player(rnd)
            make_round_player(rnd, username="amigo", is_me=False, team_index=0, died=False)
            make_round_player(
                rnd, username="rival", is_me=False, team_index=1, died=True, won=n >= 3
            )

    def test_solo_incluye_companeros(self):
        rows = agg.teammate_synergy(min_rounds=1)
        names = {r["username"] for r in rows}
        self.assertIn("amigo", names)
        self.assertNotIn("rival", names)
        self.assertEqual(rows[0]["winrate"], 75.0)
        self.assertEqual(rows[0]["rounds"], 4)
        self.assertEqual(rows[0]["kpr"], 1.0)

    def test_muestra_minima(self):
        self.assertEqual(agg.teammate_synergy(min_rounds=5), [])

    def test_un_cambio_de_nick_no_parte_la_fila(self):
        """Se agrupa por jugador, no por el nombre que tenia en esa ronda."""
        amigo = Player.objects.get(username="amigo")
        ids = list(RoundPlayer.objects.filter(player=amigo).order_by("id").values_list("id", flat=True))
        RoundPlayer.objects.filter(id__in=ids[2:]).update(username="amigo-nuevo")
        amigo.username = "amigo-nuevo"
        amigo.save()

        rows = agg.teammate_synergy(min_rounds=1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["username"], "amigo-nuevo")
        self.assertEqual(rows[0]["rounds"], 4)


CONSULATE_Y7 = 2609221242
CONSULATE_Y10 = 418126004176


def _rondas(match, ganadas: int, total: int, *, side: str = "Attack", site: str = "1F Lobby",
            spawn: str = "Garage"):
    for n in range(total):
        rnd = make_round(match, n, side=side, won=n < ganadas, site=site)
        make_round_player(rnd, side=side, spawn=spawn)


class VersionesDeMapaTests(TestCase):
    def setUp(self):
        y7 = make_match(map_name="Consulate", map_id=CONSULATE_Y7, index=0)
        _rondas(y7, 3, 4)
        y10 = make_match(map_name="Consulate", map_id=CONSULATE_Y10, index=1)
        _rondas(y10, 0, 4)

    def test_by_map_separa_las_versiones_de_un_mapa(self):
        filas = {r["map"]: r for r in agg.by_map()}
        self.assertEqual(set(filas), {"Consulate (Y7)", "Consulate (Y10)"})
        self.assertEqual(filas["Consulate (Y7)"]["attack_winrate"], 75.0)
        self.assertEqual(filas["Consulate (Y10)"]["attack_winrate"], 0.0)
        self.assertEqual(filas["Consulate (Y10)"]["map_id"], CONSULATE_Y10)
        self.assertEqual({r["slug"] for r in filas.values()}, {"consulate"})

    def test_by_map_con_map_id_cero_no_junta_mapas_distintos(self):
        _rondas(make_match(map_name="Club House", index=2), 1, 2)
        _rondas(make_match(map_name="Border", index=3), 1, 2)
        nombres = sorted(r["map"] for r in agg.by_map())
        self.assertEqual(nombres, ["Border", "Club House", "Consulate (Y10)", "Consulate (Y7)"])

    def test_by_site_separa_el_mismo_sitio_en_dos_versiones(self):
        filas = {(r["map"], r["site"]): r["rounds"] for r in agg.by_site()}
        self.assertEqual(
            filas, {("Consulate (Y7)", "1F Lobby"): 4, ("Consulate (Y10)", "1F Lobby"): 4}
        )

    def test_by_spawn_separa_por_version(self):
        filas = {(r["map"], r["spawn"]): r["winrate"] for r in agg.by_spawn()}
        self.assertEqual(
            filas, {("Consulate (Y7)", "Garage"): 75.0, ("Consulate (Y10)", "Garage"): 0.0}
        )

    def test_el_filtro_por_slug_junta_las_versiones(self):
        self.assertEqual(agg.overview(map="consulate")["overall"]["rounds"], 8)
        self.assertEqual(len(agg.by_map(map="consulate")), 2)

    def test_el_filtro_por_map_id_elige_una_version(self):
        filas = agg.by_map(map=str(CONSULATE_Y10))
        self.assertEqual([r["map"] for r in filas], ["Consulate (Y10)"])
        self.assertEqual(agg.overview(map=str(CONSULATE_Y7))["overall"]["rounds"], 4)

    def test_clutch_por_sitio_separa_el_mismo_sitio_en_dos_versiones(self):
        for indice, map_id in ((2, CONSULATE_Y7), (3, CONSULATE_Y10)):
            match = make_match(map_name="Consulate", map_id=map_id, index=indice)
            rnd = make_round(match, 0, site="1F Lobby", won=True)
            make_round_player(rnd, clutch_vs=2)
        filas = agg.clutch_by_site()
        mapas = [(f["map"], f["map_id"], f["attempts"]) for f in filas if f["kind"] == "map"]
        sitios = [(f["map"], f["site"], f["attempts"]) for f in filas if f["kind"] == "site"]
        self.assertEqual(
            sorted(mapas), [("Consulate (Y10)", CONSULATE_Y10, 1), ("Consulate (Y7)", CONSULATE_Y7, 1)]
        )
        self.assertEqual(
            sorted(sitios), [("Consulate (Y10)", "1F Lobby", 1), ("Consulate (Y7)", "1F Lobby", 1)]
        )

    def test_un_id_nombrado_igual_que_una_version_lleva_el_id(self):
        # un rework que MAPS no conoce y que el usuario llamo "Consulate" en Datos
        conocido = make_match(map_name="Consulate", map_id=379218689149, index=2)
        _rondas(conocido, 1, 1)
        nuevo = make_match(map_name="Consulate", map_id=999, index=3)
        _rondas(nuevo, 1, 1)
        nombres = sorted(r["map"] for r in agg.by_map())
        self.assertEqual(
            nombres, ["Consulate", "Consulate (Y10)", "Consulate (Y7)", "Consulate (id 999)"]
        )


def _partidas(map_name: str, map_id: int, ganadas: int, total: int, desde: int):
    for n in range(total):
        gano = n < ganadas
        match = make_match(
            map_name=map_name, map_id=map_id, index=desde + n,
            my_score=4 if gano else 2, opponent_score=2 if gano else 4,
        )
        make_round_player(make_round(match, 0, won=gano))


class MejorYPeorMapaPorVersionTests(TestCase):
    """El Inicio cuenta por version, como Mapas: un rework no suma con el viejo."""

    def test_mejor_y_peor_mapa_separan_las_versiones(self):
        # juntas, Consulate seria 3/6 = 50 %: mejor Border y peor "Consulate"
        _partidas("Consulate", CONSULATE_Y7, 3, 3, desde=0)
        _partidas("Consulate", CONSULATE_Y10, 0, 3, desde=10)
        _partidas("Border", 0, 2, 3, desde=20)
        resumen = agg.matches_summary()
        mejor, peor = resumen["best_map"], resumen["worst_map"]
        self.assertEqual((mejor["map"], mejor["map_id"], mejor["winrate"]),
                         ("Consulate (Y7)", CONSULATE_Y7, 100.0))
        self.assertEqual((peor["map"], peor["map_id"], peor["winrate"]),
                         ("Consulate (Y10)", CONSULATE_Y10, 0.0))
        self.assertEqual(mejor["slug"], "consulate")

    def test_una_version_sin_muestra_minima_no_entra(self):
        self.assertEqual(agg.MIN_PARTIDAS_MAPA, 3)
        _partidas("Consulate", CONSULATE_Y7, 2, 2, desde=0)
        _partidas("Consulate", CONSULATE_Y10, 0, 2, desde=10)
        resumen = agg.matches_summary()
        self.assertIsNone(resumen["best_map"])
        self.assertIsNone(resumen["worst_map"])
