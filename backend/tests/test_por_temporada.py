"""Tus numeros por temporada del juego, en Tendencias (ficha 180)."""

from __future__ import annotations

from django.test import SimpleTestCase, TestCase

from replays.analytics import aggregates as agg
from replays.models import Match

from .factories import make_match, make_round, make_round_player


def _partida(index: int, version: str, resultados: list[bool], *, kills: int = 1, **extra) -> Match:
    """Partida con una ronda por resultado (ataque, defensa, ataque...); mueres en las que pierdes."""
    ganadas = sum(resultados)
    match = make_match(
        index=index, my_score=ganadas, opponent_score=len(resultados) - ganadas, **extra
    )
    Match.objects.filter(pk=match.pk).update(game_version=version)
    for numero, gano in enumerate(resultados, start=1):
        rnd = make_round(match, numero, side="Attack" if numero % 2 else "Defense", won=gano)
        make_round_player(rnd, kills=kills, died=not gano)
    return match


class TemporadaDeTests(SimpleTestCase):
    def test_lo_que_sigue_al_numero_se_ignora(self):
        for version in ("Y11S3", "Y11S3_Test", "Y11S3.1", "Y11S3.0.0"):
            with self.subTest(version=version):
                self.assertEqual(agg.temporada_de(version), (11, 3))
        self.assertEqual(agg.temporada_de("Y9S12"), (9, 12))

    def test_otra_forma_no_es_una_temporada(self):
        for version in ("", None, "8111697", "Unknown(9)", "y11s3", "Y11", "Y11S", "Y11S123", "vY11S3"):
            with self.subTest(version=version):
                self.assertIsNone(agg.temporada_de(version))


class PorTemporadaTests(TestCase):
    def _temporadas(self, **filtros) -> list[str]:
        return [f["season"] for f in agg.by_season(**filtros)]

    def test_dos_versiones_de_una_temporada_suman_en_una_fila(self):
        # de distinto largo: promediar por partida daria 50 % y no 25 %
        _partida(0, "Y11S3", [True], kills=3)
        _partida(1, "Y11S3_Parche", [False, False, False])
        _partida(2, "Y11S2", [True, True], kills=2)

        nueva, vieja = self.client.get("/api/trends/").json()["by_season"]
        rating = nueva.pop("rating")
        self.assertEqual(nueva, {
            "season": "Y11S3", "matches": 2, "matches_decided": 2, "matches_won": 1,
            # 3 + 3 bajas y 3 muertes
            "match_winrate": 50.0, "rounds": 4, "rounds_won": 1, "winrate": 25.0, "kd": 2.0,
        })
        self.assertEqual(vieja["season"], "Y11S2")
        self.assertEqual((vieja["matches"], vieja["rounds"], vieja["rounds_won"]), (1, 2, 2))
        # las rondas de Y11S3 son las de Resumen sin la otra: mismo rating, misma base 1.00
        Match.objects.filter(game_version="Y11S2").update(match_type="QuickMatch")
        self.assertEqual(rating, agg.overview(match_type="Ranked")["overall"]["rating"])

    def test_ordena_por_anio_y_temporada_y_no_por_texto(self):
        for i, version in enumerate(("Y10S1", "Y11S12", "Y9S4", "Y11S3")):
            _partida(i, version, [True])
        self.assertEqual(self._temporadas(), ["Y11S12", "Y11S3", "Y10S1", "Y9S4"])

    def test_versiones_raras_van_a_sin_temporada(self):
        for i, version in enumerate(("", "8111697", "Unknown(9)", "y11s3")):
            _partida(i, version, [True])
        _partida(9, "Y8S1", [False])
        self.assertEqual([(f["season"], f["matches"]) for f in agg.by_season()], [("Y8S1", 1), ("", 4)])

    def test_las_filas_suman_las_rondas_del_resumen(self):
        for i, version in enumerate(("Y11S3", "", "Y10S1", "Y11S3.2", "raro")):
            _partida(i, version, [True] * (i + 1))
        filas = agg.by_season()
        self.assertEqual(sum(f["rounds"] for f in filas), agg.overview()["overall"]["rounds"])
        self.assertEqual(sum(f["matches"] for f in filas), 5)

    def test_una_sin_resultado_cuenta_en_partidas_y_no_en_ganadas(self):
        _partida(0, "Y11S3", [True])
        sin_resultado = _partida(1, "Y11S3", [True, False])
        Match.objects.filter(pk=sin_resultado.pk).update(won=None)
        [fila] = agg.by_season()
        self.assertEqual(
            (fila["matches"], fila["matches_decided"], fila["matches_won"], fila["match_winrate"]),
            (2, 1, 1, 100.0),
        )

    def test_respeta_los_filtros(self):
        # gana 2-1 y pierde su unica ronda de defensa
        _partida(0, "Y11S3", [True, False, True], map_name="Border")
        _partida(1, "Y10S1", [True], map_name="Bank")
        self.assertEqual(self._temporadas(map="border"), ["Y11S3"])
        por_api = self.client.get("/api/trends/?map=border").json()["by_season"]
        self.assertEqual([f["season"] for f in por_api], ["Y11S3"])
        [fila] = agg.by_season(side="Defense")
        self.assertEqual((fila["season"], fila["rounds"], fila["rounds_won"]), ("Y11S3", 1, 0))
        self.assertEqual(fila["match_winrate"], 100.0)

    def test_una_excluida_no_entra(self):
        _partida(0, "Y11S3", [True])
        _partida(1, "Y10S1", [True], excluded=True)
        self.assertEqual(self._temporadas(), ["Y11S3"])

    def test_consultas_constantes(self):
        _partida(0, "Y11S3", [True])
        _partida(1, "Y11S2", [True])
        with self.assertNumQueries(3):
            agg.by_season()
        for i in range(2, 12):
            _partida(i, f"Y{i}S1", [True, False])
        with self.assertNumQueries(3):
            agg.by_season()

    def test_sin_partidas_da_lista_vacia(self):
        self.assertEqual(self.client.get("/api/trends/").json()["by_season"], [])
