"""Las partidas a las que les falta el `.rec` de alguna ronda (ficha 161)."""

from __future__ import annotations

import tempfile
from pathlib import Path
from unittest import mock

from django.test import TestCase

from pydissect.constants import Y9S1, Y9S4
from replays.analytics.faltantes import faltan_al_principio, huecos, puede_faltar_el_final
from replays.ingest import import_match_folder

from .factories import make_match, make_round

URL = "/api/import/missing-rounds/"


def partida(numeros, *, arranca=(0, 0), **campos):
    """Una partida con esas rondas; `arranca` es el marcador de la mas baja."""
    match = make_match(**campos)
    for i, numero in enumerate(numeros):
        make_round(match, numero, score_before=list(arranca) if i == 0 else [9, 9])
    return match


class ReglaTests(TestCase):
    def test_huecos(self):
        self.assertEqual(huecos([0, 1, 3]), [2])
        self.assertEqual(huecos([5, 1, 2]), [3, 4])
        self.assertEqual(huecos([4]), [])
        self.assertEqual(huecos([]), [])

    def test_un_marcador_ilegible_no_se_afirma(self):
        for marcador in ([], None, [1], [1, 1, 1], ["1", "1"], [1, None], [-1, 2], [True, True]):
            with self.subTest(marcador=marcador):
                self.assertEqual(faltan_al_principio(marcador, Y9S4), 0)

    def test_antes_de_y9s4_no_se_afirma_el_principio(self):
        self.assertEqual(faltan_al_principio([1, 1], Y9S4 - 1), 0)
        self.assertEqual(faltan_al_principio([1, 1], Y9S4), 2)

    def test_el_final(self):
        casos = [
            ("Ranked", Y9S4, 3, 2, True),
            ("Ranked", Y9S4, 3, 3, True),
            ("Ranked", Y9S4, 4, 3, True),
            ("Ranked", Y9S4, 4, 2, False),
            ("Ranked", Y9S4, 3, 5, False),
            # sin regla no se sabe a cuantas se jugaba
            ("Custom", Y9S4, 3, 2, False),
            ("Ranked", Y9S1, 3, 2, False),
        ]
        for tipo, version, mio, suyo, espera in casos:
            with self.subTest(tipo=tipo, version=version, marcador=(mio, suyo)):
                self.assertIs(puede_faltar_el_final(tipo, version, mio, suyo), espera)


class EndpointTests(TestCase):
    def filas(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200)
        return response.json()["matches"]

    def test_un_hueco_en_el_medio(self):
        match = partida([0, 1, 3, 4, 5])
        self.assertEqual(self.filas(), [{
            "id": match.pk,
            "played_at": match.played_at.isoformat(),
            "map": "Club House",
            "score": "4-2",
            "won": True,
            "result": match.result,
            "excluded": False,
            "folder": "Match-0",
            "rounds": 5,
            "missing_start": 0,
            "missing_middle": ["R3"],
            "maybe_end": False,
        }])

    def test_faltan_las_primeras(self):
        partida([2, 3, 4, 5], arranca=(1, 1))
        [fila] = self.filas()
        self.assertEqual((fila["missing_start"], fila["missing_middle"]), (2, []))

    def test_antes_de_y9s4_el_hueco_del_medio_si_se_ve(self):
        partida([0, 2, 3, 4, 5], arranca=(1, 1), code_version=Y9S1)
        [fila] = self.filas()
        self.assertEqual((fila["missing_start"], fila["missing_middle"]), (0, ["R2"]))

    def test_numerada_desde_uno_no_falta_nada(self):
        partida(range(1, 7))
        self.assertEqual(self.filas(), [])

    def test_sin_final_en_ranked(self):
        partida(range(5), my_score=3, opponent_score=2)
        [fila] = self.filas()
        self.assertTrue(fila["maybe_end"])
        self.assertEqual((fila["missing_start"], fila["missing_middle"]), (0, []))

    def test_no_lee_el_resultado_guardado(self):
        """`won` puede ser de antes de la regla: aca dice que se gano 3-2."""
        match = partida(range(5), my_score=3, opponent_score=2)
        self.assertTrue(match.won)
        self.assertEqual(len(self.filas()), 1)

    def test_sin_regla_no_se_afirma_el_final(self):
        partida(range(5), my_score=3, opponent_score=2, match_type="Custom")
        self.assertEqual(self.filas(), [])

    def test_una_completa_no_aparece(self):
        partida(range(6), index=0)
        partida(range(8), my_score=5, opponent_score=3, index=1)
        self.assertEqual(self.filas(), [])

    def test_una_excluida_aparece_marcada(self):
        partida([0, 1, 3, 4, 5], excluded=True)
        self.assertEqual([f["excluded"] for f in self.filas()], [True])

    def test_sin_rondas(self):
        """No quedo ninguna: del final no se dice nada, falta todo."""
        make_match(my_score=3, opponent_score=2)
        [fila] = self.filas()
        self.assertEqual(
            (fila["rounds"], fila["missing_start"], fila["missing_middle"], fila["maybe_end"]),
            (0, 0, [], False),
        )

    def test_orden_y_version_del_mapa(self):
        vieja = partida([0, 2], index=0, map_id=1)
        nueva = partida([0, 2], index=5, map_id=2)
        misma_fecha = make_match(index=6, map_id=2, played_at=nueva.played_at)
        filas = self.filas()
        self.assertEqual([f["id"] for f in filas], [misma_fecha.pk, nueva.pk, vieja.pk])
        self.assertEqual(filas[0]["map"], filas[1]["map"])
        self.assertNotEqual(filas[1]["map"], filas[2]["map"])

    def test_dos_excluidas_no_pierden_la_version_del_mapa(self):
        for i in (0, 1):
            partida([0, 2], index=i, map_id=i + 1, excluded=True)
        self.assertEqual(len({f["map"] for f in self.filas()}), 2)

    def test_consultas_constantes(self):
        for desde, hasta in ((0, 2), (2, 12)):
            for i in range(desde, hasta):
                partida([0, 2], index=i)
            with self.subTest(partidas=hasta), self.assertNumQueries(3):
                self.assertEqual(len(self.filas()), hasta)

    def test_solo_get(self):
        self.assertEqual(self.client.post(URL).status_code, 405)


class AlImportarTests(TestCase):
    """Lo que el panel promete: con el archivo de vuelta, releer la carpeta la saca de la lista."""

    def _releer(self, numeros) -> list[dict]:
        # Ranked 4-2: (0-0, 1-0, 1-1, 2-1, 2-2, 3-2) antes de cada ronda
        marcadores = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 2), (4, 2)]
        rondas = [
            {
                "matchID": "sintetica",
                "roundNumber": n,
                "recordingPlayer": "yo",
                "matchType": {"name": "Ranked"},
                "codeVersion": Y9S4,
                "teams": [
                    {"startingScore": marcadores[n][i], "score": marcadores[n + 1][i], "role": rol}
                    for i, rol in enumerate(("Attack", "Defense"))
                ],
                "players": [],
                "matchFeedback": [],
            }
            for n in numeros
        ]
        lector = mock.Mock()
        lector.read.return_value.to_dict.return_value = {"rounds": rondas}
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch("replays.ingest.MatchReader", return_value=lector),
        ):
            resultado = import_match_folder(Path(tmp) / "Match-sintetica")
        self.assertTrue(resultado.ok, resultado.message)
        return self.client.get(URL).json()["matches"]

    def test_al_releer_la_carpeta_completa_sale_de_la_lista(self):
        [fila] = self._releer([2, 4])
        self.assertEqual(
            (fila["score"], fila["missing_start"], fila["missing_middle"], fila["maybe_end"]),
            ("3-2", 2, ["R4"], True),
        )
        # con un archivo mas pero no todos sigue, con lo que falta al dia
        [fila] = self._releer([2, 3, 4])
        self.assertEqual((fila["missing_start"], fila["missing_middle"]), (2, []))
        self.assertEqual(self._releer(range(6)), [])
