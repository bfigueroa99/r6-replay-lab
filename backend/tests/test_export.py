"""Tests del export a CSV."""

from __future__ import annotations

import csv
from io import StringIO

from django.test import TestCase

from replays import export
from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player


def leer(texto: str, delimiter: str = ",") -> list[dict]:
    return list(csv.DictReader(StringIO(texto), delimiter=delimiter))


class CsvTests(TestCase):
    def test_cabecera_y_filas(self):
        texto = export.to_csv([{"mapa": "Bank", "rondas": 5}, {"mapa": "Villa", "rondas": 2}])
        filas = leer(texto)
        self.assertEqual([f["mapa"] for f in filas], ["Bank", "Villa"])
        self.assertEqual(filas[0]["rondas"], "5")

    def test_columnas_son_la_union_en_orden_de_aparicion(self):
        texto = export.to_csv([{"a": 1}, {"a": 2, "b": 3}])
        self.assertEqual(texto.splitlines()[0], "a,b")
        self.assertEqual(leer(texto)[0]["b"], "")

    def test_valores_especiales(self):
        texto = export.to_csv([{"nulo": None, "si": True, "no": False, "lista": ["a", "b"]}])
        fila = leer(texto)[0]
        self.assertEqual(fila["nulo"], "")
        self.assertEqual(fila["si"], "si")
        self.assertEqual(fila["no"], "no")
        self.assertEqual(fila["lista"], "a / b")

    def test_escapa_lo_que_rompe_el_formato(self):
        texto = export.to_csv([{"sitio": '2F Bathroom, 2F "Office"'}])
        self.assertEqual(leer(texto)[0]["sitio"], '2F Bathroom, 2F "Office"')

    def test_sin_filas_devuelve_algo_valido(self):
        self.assertEqual(export.to_csv([]).strip(), "")

    def test_punto_y_coma(self):
        texto = export.to_csv([{"a": 1, "b": 2}], delimiter=";")
        self.assertEqual(texto.splitlines()[0], "a;b")


class EndpointTests(TestCase):
    def setUp(self):
        match = make_match(map_name="Bank", index=0)
        for n in range(4):
            make_round_player(make_round(match, n, side="Attack"), operator="Zofia")

    def _csv(self, url: str) -> list[dict]:
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        return leer(response.content.decode("utf-8"))

    def test_lista_las_tablas_disponibles(self):
        data = self.client.get("/api/export/").json()
        self.assertIn("maps", data["tables"])
        self.assertIn("sessions", data["tables"])

    def test_todas_las_tablas_responden(self):
        for nombre in export.table_names():
            with self.subTest(tabla=nombre):
                response = self.client.get(f"/api/export/?table={nombre}")
                self.assertEqual(response.status_code, 200)

    def test_exporta_mapas(self):
        filas = self._csv("/api/export/?table=maps")
        self.assertEqual(filas[0]["map"], "Bank")
        self.assertEqual(filas[0]["rounds"], "4")

    def test_respeta_los_filtros(self):
        self.assertEqual(len(self._csv("/api/export/?table=maps&side=Attack")), 1)
        self.assertEqual(len(self._csv("/api/export/?table=maps&side=Defense")), 0)

    def test_nombre_de_archivo_descargable(self):
        response = self.client.get("/api/export/?table=operators")
        self.assertIn("attachment", response["Content-Disposition"])
        self.assertIn("r6-operadores-", response["Content-Disposition"])

    def test_separador_alternativo(self):
        response = self.client.get("/api/export/?table=maps&sep=;")
        self.assertIn("map;", response.content.decode("utf-8").splitlines()[0])

    def test_tabla_desconocida_da_400_y_sugiere(self):
        response = self.client.get("/api/export/?table=noexiste")
        self.assertEqual(response.status_code, 400)
        self.assertIn("maps", response.json()["tables"])

    def test_base_vacia_no_revienta(self):
        from replays.models import Match

        Match.objects.all().delete()
        for nombre in export.table_names():
            with self.subTest(tabla=nombre):
                self.assertEqual(self.client.get(f"/api/export/?table={nombre}").status_code, 200)


class VersionesDeMapaCsvTests(TestCase):
    def test_el_csv_de_mapas_trae_una_fila_por_version(self):
        for i, map_id in enumerate((2609221242, 418126004176)):
            match = make_match(map_name="Consulate", map_id=map_id, index=i)
            make_round_player(make_round(match, 0))
        response = self.client.get("/api/export/?table=maps")
        filas = leer(response.content.decode("utf-8"))
        self.assertEqual(sorted(f["map"] for f in filas), ["Consulate (Y10)", "Consulate (Y7)"])
        self.assertEqual(sorted(f["map_id"] for f in filas), ["2609221242", "418126004176"])

    def test_csv_de_partidas_dice_la_version(self):
        for i, map_id in enumerate((2609221242, 418126004176)):
            match = make_match(map_name="Consulate", map_id=map_id, index=i)
            make_round_player(make_round(match, 0))
        make_round_player(make_round(make_match(map_name="Bank", index=5), 0))
        response = self.client.get("/api/export/?table=matches")
        texto = response.content.decode("utf-8")
        filas = leer(texto)
        self.assertEqual(
            [f["map_version"] for f in filas], ["Consulate (Y7)", "Consulate (Y10)", "Bank"]
        )
        self.assertEqual([f["map"] for f in filas], ["Consulate"] * 2 + ["Bank"])
        # las columnas nuevas van al final: las demas conservan su orden de antes
        cabecera = texto.splitlines()[0].split(",")
        self.assertEqual(cabecera[-2:], ["map_version", "rounds_decided"])
        sin_version = [
            {k: v for k, v in r.items() if k != "map_version"}
            for r in agg.trend_by_match(limit=1000)
        ]
        self.assertEqual([c for c in cabecera if c != "map_version"], export._columnas(sin_version))


CABECERA_POR_JUGADOR = [
    "match_id", "played_at", "map", "match_type", "round_number", "side", "username", "player_id",
    "is_me", "team", "won", "operator", "spawn", "kills", "died", "headshots", "opening_kill",
    "opening_death", "trade_kills", "was_traded", "survived", "kst", "one_vx", "clutch_vs",
    "death_elapsed",
]


class RondasPorJugadorTests(TestCase):
    def _ronda(self, match, numero, *, side="Attack", mi_equipo=0, mio=None, **campos):
        """Una ronda con tu fila, un companero y un rival."""
        ronda = make_round(match, numero, side=side, **campos)
        otro_lado = "Defense" if side == "Attack" else "Attack"
        # la columna no admite nulo: sin ganador el import guarda False, y la
        # fabrica no puede copiar el None de la ronda
        gano = bool(ronda.my_team_won)
        make_round_player(ronda, team_index=mi_equipo, won=gano, **(mio or {}))
        make_round_player(ronda, username="amigo", is_me=False, team_index=mi_equipo, won=gano)
        make_round_player(
            ronda, username="rival", is_me=False, side=otro_lado, team_index=1 - mi_equipo, won=False
        )
        return ronda

    def _texto(self, query=""):
        response = self.client.get(f"/api/export/?table=round_players{query}")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn("r6-rondas-por-jugador-", response["Content-Disposition"])
        return response.content.decode("utf-8")

    def _filas(self, query=""):
        return leer(self._texto(query))

    def test_una_fila_por_jugador_y_ronda(self):
        self.assertIn("round_players", self.client.get("/api/export/").json()["tables"])
        match = make_match(map_name="Bank")
        self._ronda(match, 0)
        self._ronda(match, 1)
        filas = self._filas()
        self.assertEqual(
            [(f["round_number"], f["username"], f["is_me"]) for f in filas],
            [
                ("1", "BearF99", "si"), ("1", "amigo", "no"), ("1", "rival", "no"),
                ("2", "BearF99", "si"), ("2", "amigo", "no"), ("2", "rival", "no"),
            ],
        )

    def test_cabecera_fija(self):
        self._ronda(make_match(), 0)
        self.assertEqual(self._texto().splitlines()[0].split(","), CABECERA_POR_JUGADOR)

    def test_sin_filas_queda_la_cabecera(self):
        self.assertEqual(self._texto(), ",".join(CABECERA_POR_JUGADOR) + "\r\n")

    def test_los_valores_de_una_fila(self):
        match = make_match(map_name="Bank", match_type="Unranked")
        self._ronda(match, 2, mio={
            "operator": "Ash", "spawn": "Boulevard", "kills": 3, "headshots": 2, "opening_kill": True,
            "trade_kills": 1, "was_traded": True, "one_vx": 2, "clutch_vs": 4, "death_elapsed": 41.5,
        })
        mia = self._filas()[0]
        self.assertEqual(mia, {
            "match_id": str(match.id), "played_at": "2026-09-01T20:00:00", "map": "Bank",
            "match_type": "Unranked", "round_number": "3", "side": "Attack", "username": "BearF99",
            "player_id": str(match.rounds.get().players.get(is_me=True).player_id), "is_me": "si",
            "team": "propio", "won": "si", "operator": "Ash", "spawn": "Boulevard", "kills": "3",
            "died": "si", "headshots": "2", "opening_kill": "si", "opening_death": "no",
            "trade_kills": "1", "was_traded": "si", "survived": "no", "kst": "si", "one_vx": "2",
            "clutch_vs": "4", "death_elapsed": "41.5",
        })

    def test_quien_sobrevive_no_tiene_segundo_de_muerte(self):
        self._ronda(make_match(), 0, mio={"died": False})
        self.assertEqual(self._filas()[0]["death_elapsed"], "")

    def test_una_ronda_sin_ganador_no_figura_perdida(self):
        self._ronda(make_match(), 0, won=None)
        self.assertEqual([f["won"] for f in self._filas()], ["", "", ""])

    def test_el_lado_filtra_tus_rondas_y_trae_a_los_dos_equipos(self):
        match = make_match()
        self._ronda(match, 0, side="Attack")
        self._ronda(match, 1, side="Defense")
        filas = self._filas("&side=Attack")
        self.assertEqual(
            [(f["round_number"], f["side"]) for f in filas],
            [("1", "Attack"), ("1", "Attack"), ("1", "Defense")],
        )

    def test_propio_y_rival_segun_tu_fila(self):
        # `Match.my_team_index` dice 0 y tu fila 1: manda tu fila
        self._ronda(make_match(), 0, mi_equipo=1)
        # y tu fila abre la ronda aunque tu equipo sea el segundo
        self.assertEqual(
            [(f["username"], f["team"]) for f in self._filas()],
            [("BearF99", "propio"), ("rival", "rival"), ("amigo", "propio")],
        )

    def test_ronda_en_que_no_jugaste_no_sale(self):
        match = make_match()
        self._ronda(match, 0)
        make_round_player(make_round(match, 1), username="amigo", is_me=False)
        self.assertEqual({f["round_number"] for f in self._filas()}, {"1"})

    def test_la_partida_mas_nueva_primero_y_sus_rondas_en_orden(self):
        for index in (0, 1):
            match = make_match(index=index)
            for numero in (1, 0):
                make_round_player(make_round(match, numero))
        nueva, vieja = match.id, match.id - 1
        self.assertEqual(
            [(int(f["match_id"]), f["round_number"]) for f in self._filas()],
            [(nueva, "1"), (nueva, "2"), (vieja, "1"), (vieja, "2")],
        )

    def test_un_nick_que_parece_formula_va_con_apostrofo(self):
        ronda = make_round(make_match(), 0)
        make_round_player(ronda)
        nicks = ["=1+1", "+x", "-x", "@x", "\tx", "\rx", "a=b"]
        for nick in nicks:
            make_round_player(ronda, username=nick, is_me=False, team_index=1)
        filas = self._filas()[1:]
        self.assertEqual(
            [f["username"] for f in filas], [f"'{n}" for n in nicks[:-1]] + ["a=b"]
        )
        ids = ronda.players.filter(is_me=False).order_by("player_id")
        self.assertEqual([int(f["player_id"]) for f in filas], [p.player_id for p in ids])

    def test_dos_versiones_del_mapa(self):
        for i, map_id in enumerate((2609221242, 418126004176)):
            self._ronda(make_match(map_name="Consulate", map_id=map_id, index=i), 0)
        self.assertEqual({f["map"] for f in self._filas()}, {"Consulate (Y7)", "Consulate (Y10)"})

    def test_consultas_constantes(self):
        self._ronda(make_match(), 0)
        with self.assertNumQueries(2):
            self.assertEqual(len(agg.round_players()), 3)
        for i in range(1, 4):
            match = make_match(map_name="Villa", index=i)
            for numero in range(3):
                self._ronda(match, numero)
        with self.assertNumQueries(2):
            self.assertEqual(len(agg.round_players()), 30)

    def test_las_otras_tablas_no_cambian_de_cabecera(self):
        self._ronda(make_match(), 0)
        cabecera = self.client.get("/api/export/?table=maps").content.decode().splitlines()[0]
        self.assertEqual(cabecera.split(","), export._columnas(agg.by_map(min_rounds=1)))
