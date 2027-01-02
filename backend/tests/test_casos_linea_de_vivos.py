"""Los casos de la linea de vivos (frontend) contra `ventaja_maxima` (backend).

`frontend/src/lineaDeVivos.js` repite en el navegador el recorrido que decide el
+N de la pestaña; los dos lados leen los mismos casos para que la tira y la
marca no se contradigan sin que caiga un test.
"""

from __future__ import annotations

import json
from pathlib import Path

from django.test import SimpleTestCase

from replays.analytics.metrics import ventaja_maxima

CASOS = Path(__file__).resolve().parents[2] / "frontend" / "src" / "casosLineaDeVivos.json"


def mayor_de_la_tira(pasos: list[list]) -> int | None:
    """El mayor `mios - suyos` sin el arranque y hasta el primer equipo en cero."""
    diferencias = []
    for mios, suyos, _ in pasos[1:]:
        if not mios or not suyos:
            break
        diferencias.append(mios - suyos)
    return max(diferencias, default=None)


class CasosLineaDeVivosTests(SimpleTestCase):
    def setUp(self):
        self.casos = json.loads(CASOS.read_text(encoding="utf-8"))

    def test_la_ventaja_de_cada_caso_es_la_del_servidor(self):
        self.assertGreaterEqual(len(self.casos), 12)
        for caso in self.casos:
            with self.subTest(caso["nombre"]):
                eventos = [
                    {"kind": kind, "actor": actor, "target": target, "clock": clock}
                    for kind, actor, target, clock, _ in caso["eventos"]
                ]
                self.assertEqual(
                    ventaja_maxima(eventos, dict(caso["jugadores"]), caso["equipo"]),
                    caso["max_advantage"],
                )

    def test_la_ventaja_de_cada_caso_es_la_mayor_de_su_tira(self):
        for caso in self.casos:
            with self.subTest(caso["nombre"]):
                self.assertEqual(mayor_de_la_tira(caso["pasos"]), caso["max_advantage"])
