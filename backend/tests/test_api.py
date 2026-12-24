"""Tests de la API: contratos de respuesta y filtros."""

from __future__ import annotations

import json
import tempfile
from datetime import datetime, timedelta

from django.test import TestCase

from replays.models import Match, Player
from replays.recompute import recompute

from .factories import make_event, make_match, make_round, make_round_player


class EmptyApiTests(TestCase):
    """Con la base vacia todo tiene que responder 200, no reventar."""

    ENDPOINTS = [
        "/api/health/",
        "/api/filters/",
        "/api/overview/",
        "/api/coach/",
        "/api/operators/",
        "/api/operators/catalog/",
        "/api/trends/",
        "/api/teammates/",
        "/api/matches/",
        "/api/import/status/",
        "/api/import/missing-rounds/",
    ]

    def test_todos_responden(self):
        for url in self.ENDPOINTS:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertIsInstance(json.loads(response.content), dict)

    def test_partida_inexistente_da_404(self):
        response = self.client.get("/api/matches/999/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertIn("error", response.json())

    def test_una_ruta_desconocida_de_la_api_da_404_json(self):
        # sin esto el atrapa-todo de la SPA devolvia el index.html con 200
        for url in ("/api/nada/", "/api/nada"):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response["Content-Type"], "application/json")
                self.assertIn("error", response.json())

    def test_un_post_a_una_ruta_desconocida_de_la_api_da_404_json(self):
        cliente = self.client_class(enforce_csrf_checks=True)
        response = cliente.post("/api/nada/", data="{}", content_type="application/json")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")

    def test_una_partida_con_id_no_numerico_da_404_json(self):
        response = self.client.get("/api/matches/abc/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertIn("error", response.json())

    def test_fuera_de_la_api_se_sigue_sirviendo_la_spa(self):
        response = self.client.get("/partidas/999999")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("text/html"))

    def test_teammates_trae_by_stack_con_base_vacia(self):
        datos = self.client.get("/api/teammates/").json()["by_stack"]
        self.assertEqual([f["group"] for f in datos["rows"]], ["solo", "duo", "trio", "stack"])
        self.assertTrue(all(f["matches"] == 0 for f in datos["rows"]))
        self.assertEqual(datos["regulars"], [])


class PopulatedApiTests(TestCase):
    def setUp(self):
        self.match = make_match(map_name="Club House", index=0, my_score=4, opponent_score=2)
        for n in range(6):
            side = "Attack" if n % 2 == 0 else "Defense"
            rnd = make_round(self.match, n, side=side, won=n < 4)
            make_round_player(rnd, side=side, kills=1, headshots=1, opening_kill=n == 0)
            make_round_player(rnd, username="rival", is_me=False, team_index=1, side=side)
            make_event(rnd, 0, "BearF99", "rival", clock=140.0, headshot=True)

        other = make_match(map_name="Border", index=1, my_score=2, opponent_score=4)
        rnd = make_round(other, 0, side="Defense", won=False, site="1F Bathroom, 1F Tellers")
        make_round_player(rnd, side="Defense", operator="Mute", kills=0)

    def test_health_reporta_el_jugador(self):
        data = self.client.get("/api/health/").json()
        self.assertEqual(data["player"], "BearF99")
        self.assertEqual(data["matches"], 2)
        self.assertEqual(data["rounds"], 7)

    def test_overview_trae_general_ataque_y_defensa(self):
        data = self.client.get("/api/overview/").json()
        self.assertEqual(data["overall"]["rounds"], 7)
        self.assertEqual(data["attack"]["rounds"], 3)
        self.assertEqual(data["defense"]["rounds"], 4)
        self.assertIn("data_health", data)
        self.assertIn("recent_form", data)

    def test_overview_respeta_el_filtro_de_lado(self):
        data = self.client.get("/api/overview/?side=Attack").json()
        self.assertEqual(data["overall"]["rounds"], 3)

    def test_overview_respeta_el_filtro_de_mapa(self):
        data = self.client.get("/api/overview/?map=border").json()
        self.assertEqual(data["overall"]["rounds"], 1)

    def test_filters_lista_opciones_reales(self):
        data = self.client.get("/api/filters/").json()
        self.assertIn("Mute", data["operators"])
        slugs = {m["map_slug"] for m in data["maps"]}
        self.assertEqual(slugs, {"club-house", "border"})
        self.assertEqual(data["match_types"], ["Ranked"])

    def test_lista_de_partidas(self):
        data = self.client.get("/api/matches/").json()
        self.assertEqual(data["total"], 2)
        first = data["matches"][0]
        self.assertIn(first["result"], ("victoria", "derrota", "empate"))
        self.assertEqual(first["score"], f"{first['my_score']}-{first['opponent_score']}")

    def test_lista_pagina(self):
        data = self.client.get("/api/matches/?limit=1&offset=1").json()
        self.assertEqual(len(data["matches"]), 1)
        self.assertEqual(data["offset"], 1)

    def test_detalle_de_partida_trae_multikills_en_scoreboard_y_my_totals(self):
        data = self.client.get(f"/api/matches/{self.match.id}/").json()
        claves = {"k2", "k3", "k4", "aces", "multikill_rounds"}
        for fila in data["scoreboard"]:
            self.assertTrue(claves <= set(fila))
        self.assertTrue(claves <= set(data["my_totals"]))

    def test_detalle_de_partida(self):
        data = self.client.get(f"/api/matches/{self.match.id}/").json()
        self.assertEqual(data["match"]["map"], "Club House")
        self.assertEqual(len(data["rounds"]), 6)
        first = data["rounds"][0]
        self.assertEqual(first["label"], "R1")
        self.assertEqual(len(first["events"]), 1)
        self.assertEqual(first["events"][0]["actor"], "BearF99")
        self.assertTrue(any(p["is_me"] for p in first["players"]))
        self.assertTrue(data["scoreboard"])
        self.assertEqual(data["my_totals"]["rounds"], 6)

    def test_trends(self):
        data = self.client.get("/api/trends/").json()
        self.assertTrue(data["by_match"])
        self.assertTrue(data["by_day"])
        self.assertTrue(data["by_round_number"])

    def test_teammates_trae_by_stack(self):
        resp = self.client.get("/api/teammates/")
        self.assertEqual(resp.status_code, 200)
        filas = resp.json()["by_stack"]["rows"]
        self.assertEqual([f["group"] for f in filas], ["solo", "duo", "trio", "stack"])
        for fila in filas:
            self.assertTrue({"matches", "matches_won", "match_winrate", "rounds", "rounds_won",
                             "winrate", "rating"} <= set(fila))
        self.assertEqual(filas[0]["matches"], 2)

    def test_trends_trae_by_margin(self):
        resp = self.client.get("/api/trends/")
        self.assertEqual(resp.status_code, 200)
        filas = resp.json()["by_margin"]["rows"]
        self.assertEqual([f["margin"] for f in filas], ["overtime", "1", "2", "3+"])

    def test_trends_trae_by_round_length(self):
        resp = self.client.get("/api/trends/")
        self.assertEqual(resp.status_code, 200)
        datos = resp.json()["by_round_length"]
        self.assertEqual([f["length"] for f in datos["rows"]],
                         ["0-45", "45-90", "90-135", "135+", "plant"])
        self.assertEqual(set(datos["summary"]), {"Attack", "Defense", "total"})
        self.assertIn("rounds_unknown_clock", datos)

    def test_coach_devuelve_estructura_estable(self):
        data = self.client.get("/api/coach/").json()
        self.assertIn("insights", data)
        self.assertIn("totals", data)
        for insight in data["insights"]:
            self.assertEqual(
                set(insight) >= {"key", "severity", "title", "detail", "action"}, True
            )


class CatalogoOperadoresTests(TestCase):
    """El catalogo alimenta la ruleta: tiene que estar completo aunque no haya replays."""

    def test_con_la_base_vacia_trae_la_tabla_del_parser(self):
        data = self.client.get("/api/operators/catalog/").json()
        nombres = {o["name"]: o["side"] for o in data["operators"]}
        self.assertEqual(nombres["Ash"], "Attack")
        self.assertEqual(nombres["Mute"], "Defense")
        self.assertGreater(len(nombres), 60)
        self.assertNotIn("Recruit", nombres)

    def test_viene_ordenado_por_nombre(self):
        data = self.client.get("/api/operators/catalog/").json()
        nombres = [o["name"] for o in data["operators"]]
        self.assertEqual(nombres, sorted(nombres, key=str.lower))

    def test_suma_operadores_nuevos_vistos_en_las_rondas(self):
        match = make_match(map_name="Bank", index=0)
        rnd = make_round(match, 0, side="Defense")
        make_round_player(rnd, side="Defense", operator="Nuevita")
        make_round_player(rnd, username="rival", is_me=False, team_index=1, side="Attack", operator="Unknown(123)")
        data = self.client.get("/api/operators/catalog/").json()
        nombres = {o["name"]: o["side"] for o in data["operators"]}
        self.assertEqual(nombres["Nuevita"], "Defense")
        self.assertNotIn("Unknown(123)", nombres)

    def test_un_operador_conocido_no_cambia_de_lado_por_una_ronda_rara(self):
        match = make_match(map_name="Bank", index=0)
        rnd = make_round(match, 0, side="Attack")
        make_round_player(rnd, side="Attack", operator="Mute")
        data = self.client.get("/api/operators/catalog/").json()
        nombres = {o["name"]: o["side"] for o in data["operators"]}
        self.assertEqual(nombres["Mute"], "Defense")


class ParametrosInvalidosTests(TestCase):
    """La query string viene del usuario: ningun valor raro puede dar 500."""

    def setUp(self):
        for i in range(3):
            match = make_match(index=i)
            for n in range(2):
                make_round_player(make_round(match, n))

    def test_limites_negativos_o_absurdos_no_revientan(self):
        urls = [
            "/api/matches/?limit=-5",
            "/api/matches/?limit=0&offset=-3",
            "/api/matches/?limit=abc&offset=xyz",
            "/api/trends/?limit=-1",
            "/api/trends/?limit=0",
            "/api/operators/?min_rounds=-2",
            "/api/teammates/?min_rounds=0",
            "/api/overview/?days=-5",
            "/api/overview/?since=no-es-una-fecha",
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_un_days_enorme_no_revienta_ningun_endpoint(self):
        """`timedelta` desborda con dias absurdos: tiene que ignorarse, no dar 500."""
        endpoints = [
            "overview",
            "coach",
            "operators",
            "trends",
            "teammates",
            "duels",
            "sessions",
            "compare",
            f"players/{Player.objects.first().pk}",
            "export",
        ]
        for endpoint in endpoints:
            for days in ("1000000", "99999999999"):
                with self.subTest(endpoint=endpoint, days=days):
                    respuesta = self.client.get(f"/api/{endpoint}/?table=maps&days={days}")
                    self.assertEqual(respuesta.status_code, 200)

    def test_un_days_desbordado_se_ignora_como_cualquier_valor_invalido(self):
        sin_filtro = self.client.get("/api/overview/").json()
        desbordado = self.client.get("/api/overview/?days=1000000").json()
        self.assertEqual(desbordado, sin_filtro)

    def test_un_days_normal_sigue_filtrando(self):
        # Las factories fechan en 2026-09; una sola partida queda dentro de la ventana.
        Match.objects.filter(pk=Match.objects.first().pk).update(
            played_at=datetime.now() - timedelta(days=1)
        )
        sin_filtro = self.client.get("/api/overview/").json()
        ultima_semana = self.client.get("/api/overview/?days=7").json()
        self.assertIn("since", ultima_semana.pop("filters"))
        sin_filtro.pop("filters")
        self.assertEqual(sin_filtro["overall"]["matches"], 3)
        self.assertEqual(ultima_semana["overall"]["matches"], 1)

    def test_el_limite_se_acota_al_rango(self):
        data = self.client.get("/api/matches/?limit=-5").json()
        self.assertEqual(data["limit"], 1)
        self.assertEqual(len(data["matches"]), 1)
        self.assertEqual(self.client.get("/api/matches/?limit=9999").json()["limit"], 200)
        self.assertEqual(self.client.get("/api/matches/?offset=-9").json()["offset"], 0)

    def test_las_partidas_de_la_pagina_traen_sus_propias_stats(self):
        """El agregado se limita a la pagina, asi que no puede mezclar partidas."""
        page = self.client.get("/api/matches/?limit=1").json()["matches"]
        self.assertEqual(len(page), 1)
        self.assertEqual(page[0]["my_kills"], 2)  # 2 rondas x 1 kill de esa partida


class ImportEndpointTests(TestCase):
    def test_import_status_no_falla_sin_carpeta(self):
        with self.settings(REPLAY_DIR="/ruta/que/no/existe"):
            data = self.client.get("/api/import/status/").json()
            self.assertEqual(data["folders_on_disk"], 0)
            self.assertEqual(data["pending"], [])

    def test_import_requiere_post(self):
        self.assertEqual(self.client.get("/api/import/").status_code, 405)

    def test_import_sin_replays_no_importa_nada(self):
        with self.settings(REPLAY_DIR="/ruta/que/no/existe"):
            data = self.client.post("/api/import/", data="{}", content_type="application/json").json()
            self.assertEqual(data["count"], 0)
            self.assertEqual(Match.objects.count(), 0)


class SpaTests(TestCase):
    def test_la_raiz_sirve_algo_util(self):
        """Con el front compilado devuelve index.html; sin compilar, instrucciones."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = (
            b"".join(response.streaming_content)
            if response.streaming
            else response.content
        )
        self.assertIn(b"R6 Replay Lab", body)

    def test_no_se_puede_salir_del_dist(self):
        response = self.client.get("/../backend/config/settings.py")
        self.assertEqual(response.status_code, 200)  # cae al index del SPA
        body = (
            b"".join(response.streaming_content)
            if response.streaming
            else response.content
        )
        self.assertNotIn(b"SECRET_KEY", body)


class CarpetaDeReplaysTests(TestCase):
    """La UI tiene que poder decir si la carpeta vigilada existe o no."""

    def test_health_y_status_dicen_si_la_carpeta_existe(self):
        with self.settings(REPLAY_DIR="/no/existe/MatchReplay"):
            self.assertFalse(self.client.get("/api/health/").json()["replay_dir_exists"])
            self.assertFalse(self.client.get("/api/import/status/").json()["replay_dir_exists"])
        with tempfile.TemporaryDirectory() as tmp, self.settings(REPLAY_DIR=tmp):
            self.assertTrue(self.client.get("/api/health/").json()["replay_dir_exists"])


class VersionesDeMapaApiTests(TestCase):
    def setUp(self):
        for i, map_id in enumerate((2609221242, 418126004176)):
            match = make_match(map_name="Consulate", map_id=map_id, index=i)
            make_round_player(make_round(match, 0))
        make_round_player(make_round(make_match(map_name="Kanal", map_id=1460220617, index=2), 0))

    def test_filters_ofrece_las_versiones_solo_si_hay_dos(self):
        mapas = {m["map_slug"]: m for m in self.client.get("/api/filters/").json()["maps"]}
        self.assertEqual(mapas["kanal"]["versions"], [])
        self.assertEqual(
            mapas["consulate"]["versions"],
            [
                {"map_id": 2609221242, "label": "Consulate (Y7)"},
                {"map_id": 418126004176, "label": "Consulate (Y10)"},
            ],
        )
        self.assertEqual(mapas["consulate"]["map_name"], "Consulate")

    def test_match_list_filtra_por_map_id(self):
        self.assertEqual(self.client.get("/api/matches/?map=consulate").json()["total"], 2)
        data = self.client.get("/api/matches/?map=418126004176").json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["matches"][0]["played_at"][:13], "2026-09-01T21")

    def test_un_map_raro_no_da_500(self):
        for valor in ("²", "99999999999999999999999", "-1"):
            with self.subTest(valor=valor):
                self.assertEqual(self.client.get(f"/api/matches/?map={valor}").status_code, 200)
                self.assertEqual(self.client.get(f"/api/overview/?map={valor}").status_code, 200)


class PartidaIncompletaApiTests(TestCase):
    def test_la_ranked_incompleta_sale_del_winrate_de_partidas(self):
        # importada antes del arreglo como victoria; `recompute` la deja sin resultado
        incompleta = make_match(index=0, my_score=3, opponent_score=2)
        ganada = make_match(index=1, my_score=4, opponent_score=1)
        for partida in (incompleta, ganada):
            make_round_player(make_round(partida, 0))
        recompute()

        resumen = self.client.get("/api/overview/").json()["matches_summary"]
        self.assertEqual(resumen["matches_decided"], 1)
        self.assertEqual(resumen["match_winrate"], 100)

        filas = self.client.get("/api/matches/").json()["matches"]
        por_id = {fila["id"]: fila for fila in filas}
        self.assertEqual(por_id[incompleta.pk]["result"], "incompleta")
        self.assertEqual(por_id[ganada.pk]["result"], "victoria")
