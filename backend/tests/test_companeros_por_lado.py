"""Sinergia partida por tu lado: con quien te va bien atacando y con quien defendiendo."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player


def por_nombre(data: dict) -> dict[str, dict]:
    return {f["username"]: f for f in data["rows"]}


class CompanerosPorLadoTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def ronda(self, side="Attack", *, won=True, mates=("Seba",), rivales=(), kills=1, mate_kills=1,
              match=None):
        self.numero += 1
        rnd = make_round(match or self.match, self.numero, side=side, won=won)
        make_round_player(rnd, kills=kills)
        for nick in mates:
            make_round_player(rnd, username=nick, is_me=False, kills=mate_kills)
        for nick in rivales:
            make_round_player(rnd, username=nick, is_me=False, team_index=1, won=not won)
        return rnd

    def test_parte_por_tu_lado(self):
        for _ in range(3):
            self.ronda("Attack", won=True)
        for _ in range(2):
            self.ronda("Defense", won=False)
        seba = por_nombre(agg.teammate_synergy_by_side(min_rounds=1))["Seba"]
        self.assertEqual(seba["rounds"], 5)
        ataque, defensa = seba["attack"], seba["defense"]
        self.assertEqual((ataque["rounds"], ataque["rounds_won"], ataque["winrate"]), (3, 3, 100.0))
        self.assertEqual((defensa["rounds"], defensa["rounds_won"], defensa["winrate"]), (2, 0, 0.0))

    def test_los_lados_suman_el_total_menos_las_rondas_sin_lado(self):
        self.ronda("Attack")
        self.ronda("Defense")
        self.ronda("Defense")
        self.ronda("")
        seba = por_nombre(agg.teammate_synergy_by_side(min_rounds=4))["Seba"]
        self.assertEqual(
            (seba["rounds"], seba["attack"]["rounds"], seba["defense"]["rounds"]), (4, 1, 2)
        )

    def test_el_total_es_el_de_sinergia(self):
        otra = make_match(map_name="Border", index=1)
        for i in range(6):
            self.ronda("Attack" if i % 2 else "Defense", mates=("Seba", "Nico"), rivales=("Zeta",))
        self.ronda(mates=("Seba", "Chamo"), match=otra)
        self.ronda(mates=("Nico",), rivales=("Seba",), match=otra)
        for filtros in ({}, {"map": "border"}):
            for minimo in (1, 2, 7):
                with self.subTest(filtros=filtros, minimo=minimo):
                    self.assertEqual(
                        [
                            (f["username"], f["rounds"])
                            for f in agg.teammate_synergy_by_side(min_rounds=minimo, **filtros)["rows"]
                        ],
                        [
                            (f["username"], f["rounds"])
                            for f in agg.teammate_synergy(min_rounds=minimo, **filtros)
                        ],
                    )

    def test_el_rating_es_el_tuyo_en_esas_rondas(self):
        self.ronda("Attack", kills=3, mate_kills=0)
        self.ronda("Attack", kills=2, mate_kills=0)
        self.ronda("Defense", kills=0, mate_kills=5)
        # sin Seba: mueve el 1.00, no lo que hiciste con el
        self.ronda("Defense", kills=1, mates=())
        seba = por_nombre(agg.teammate_synergy_by_side(min_rounds=1))["Seba"]
        self.assertEqual(seba["attack"]["rating"], agg.totals(agg.base_queryset(side="Attack"))["rating"])
        self.assertGreater(seba["attack"]["rating"], 1)
        self.assertLess(seba["defense"]["rating"], 1)

    def test_dos_companeros_en_la_misma_ronda_no_duplican(self):
        self.ronda(mates=("Seba", "Nico"))
        self.ronda(mates=("Seba",), won=False)
        data = agg.teammate_synergy_by_side(min_rounds=1)
        filas = por_nombre(data)
        self.assertEqual(filas["Seba"]["attack"]["rounds"], 2)
        self.assertEqual(filas["Nico"]["attack"]["rounds"], 1)
        yo = data["me"]["attack"]
        self.assertEqual((yo["rounds"], yo["rounds_won"], yo["winrate"]), (2, 1, 50.0))

    def test_tu_referencia_cuenta_tambien_las_rondas_sin_el(self):
        self.ronda("Attack", won=True)
        self.ronda("Attack", won=False, mates=())
        data = agg.teammate_synergy_by_side(min_rounds=1)
        self.assertEqual(data["me"]["attack"]["winrate"], 50.0)
        self.assertEqual(data["me"]["attack"]["rating"], agg.totals(agg.base_queryset(side="Attack"))["rating"])
        self.assertEqual(por_nombre(data)["Seba"]["attack"]["winrate"], 100.0)

    def test_un_rival_no_cuenta(self):
        self.ronda(mates=("Seba",), rivales=("Zeta",))
        self.ronda(mates=(), rivales=("Seba",))
        filas = por_nombre(agg.teammate_synergy_by_side(min_rounds=1))
        self.assertEqual(list(filas), ["Seba"])
        self.assertEqual(filas["Seba"]["rounds"], 1)

    def test_un_cambio_de_nick_no_parte_la_fila(self):
        self.ronda("Attack")
        rnd = self.ronda("Defense")
        rnd.players.filter(is_me=False).update(username="Seba_viejo")
        filas = agg.teammate_synergy_by_side(min_rounds=1)["rows"]
        self.assertEqual([(f["username"], f["rounds"]) for f in filas], [("Seba", 2)])

    def test_muestra_chica_por_lado_en_el_borde(self):
        for _ in range(3):
            self.ronda("Attack", mates=("Seba", "Nico"))
        for _ in range(2):
            self.ronda("Defense")
        data = agg.teammate_synergy_by_side(min_rounds=3)
        filas = por_nombre(data)
        self.assertEqual(data["min_rounds"], 3)
        self.assertIs(filas["Seba"]["attack"]["low_sample"], False)
        self.assertIs(filas["Seba"]["defense"]["low_sample"], True)
        # sin rondas no hay muestra que avisar: la celda sale vacia
        self.assertIs(filas["Nico"]["defense"]["low_sample"], False)

    def test_filtro_de_lado_deja_el_otro_en_cero(self):
        self.ronda("Attack")
        self.ronda("Defense")
        response = self.client.get("/api/teammates/", {"side": "Attack", "min_rounds": 1})
        self.assertEqual(response.status_code, 200)
        data = response.json()["synergy_by_side"]
        vacia = {"rounds": 0, "rounds_won": 0, "winrate": None, "rating": None, "low_sample": False}
        self.assertEqual(data["rows"][0]["defense"], vacia)
        self.assertEqual(data["me"]["defense"], vacia)
        self.assertEqual(data["rows"][0]["attack"]["rounds"], 1)

    def test_sin_datos_no_rompe(self):
        data = agg.teammate_synergy_by_side()
        self.assertEqual((data["min_rounds"], data["rows"]), (10, []))
        self.assertIsNone(data["me"]["attack"]["winrate"])

    def test_consultas_constantes(self):
        self.ronda()
        with self.assertNumQueries(3):
            self.assertEqual(len(agg.teammate_synergy_by_side(min_rounds=1)["rows"]), 1)
        self.ronda("Defense", mates=("Seba", "Nico", "Chamo"))
        with self.assertNumQueries(3):
            self.assertEqual(len(agg.teammate_synergy_by_side(min_rounds=1)["rows"]), 3)

    def test_el_csv_de_companeros_no_cambia_de_columnas(self):
        self.ronda()
        response = self.client.get("/api/export/", {"table": "teammates"})
        self.assertEqual(response.status_code, 200)
        cabecera = b"".join(response.streaming_content) if response.streaming else response.content
        self.assertNotIn("attack", cabecera.decode("utf-8-sig").splitlines()[0])
