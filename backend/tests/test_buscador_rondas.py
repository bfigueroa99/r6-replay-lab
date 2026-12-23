"""Buscador de rondas: todas tus rondas de un tipo, de la mas nueva a la mas vieja."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src" / "buscadorRondas.js"


class BuscadorRondasTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = -1

    def ronda(self, *, won: bool | None = True, side: str = "Attack", match=None,
              site: str = "B Church, B Arsenal Room", **mia):
        self.numero += 1
        rnd = make_round(match or self.match, self.numero, side=side, won=won, site=site)
        # RoundPlayer.won no admite nulo: una ronda sin ganador se guarda como no ganada
        make_round_player(rnd, won=bool(won), **mia)
        return rnd.number

    def numeros(self, kind: str | None = None, **kwargs) -> list[int]:
        return [f["number"] for f in agg.find_rounds(kind, **kwargs)["rounds"]]

    # --- un test por tipo: una ronda que entra y otra que falla en lo justo

    def test_clutch_ganado(self):
        entra = self.ronda(one_vx=2, clutch_vs=2)
        self.ronda(one_vx=0, clutch_vs=0)
        self.assertEqual(self.numeros("clutch-ganado"), [entra])

    def test_clutch_perdido_no_trae_el_ganado_ni_el_sin_ganador(self):
        entra = self.ronda(clutch_vs=2, won=False)
        self.ronda(clutch_vs=2, one_vx=2, won=True)
        self.ronda(clutch_vs=1, won=None)
        self.ronda(clutch_vs=0, won=False)
        self.assertEqual(self.numeros("clutch-perdido"), [entra])

    def test_apertura_ganada(self):
        entra = self.ronda(opening_kill=True)
        self.ronda(opening_death=True)
        self.assertEqual(self.numeros("apertura-ganada"), [entra])

    def test_apertura_perdida_trae_con_y_sin_trade(self):
        con_trade = self.ronda(opening_death=True, was_traded=True)
        sin_trade = self.ronda(opening_death=True)
        self.ronda(opening_kill=True)
        self.assertEqual(self.numeros("apertura-perdida"), [sin_trade, con_trade])

    def test_apertura_sin_trade_deja_fuera_la_devuelta(self):
        entra = self.ronda(opening_death=True)
        self.ronda(opening_death=True, was_traded=True)
        self.ronda(opening_death=False)
        self.assertEqual(self.numeros("apertura-sin-trade"), [entra])

    def test_muerte_sin_trade(self):
        entra = self.ronda(died=True)
        self.ronda(died=True, was_traded=True)
        self.ronda(died=False)
        self.assertEqual(self.numeros("muerte-sin-trade"), [entra])

    def test_tres_bajas_o_mas_en_el_borde(self):
        self.ronda(kills=2)
        tres = self.ronda(kills=3)
        ace = self.ronda(kills=5)
        self.assertEqual(self.numeros("tres-bajas"), [ace, tres])

    def test_perdida_vivo_no_trae_la_ganada_ni_la_sin_ganador(self):
        entra = self.ronda(died=False, won=False)
        self.ronda(died=False, won=True)
        self.ronda(died=False, won=None)
        self.ronda(died=True, won=False)
        self.assertEqual(self.numeros("perdida-vivo"), [entra])

    def test_tipo_desconocido_son_todas(self):
        self.ronda(kills=0)
        self.ronda(kills=4)
        for kind in (None, "", "no-existe", "TRES-BAJAS"):
            with self.subTest(kind=kind):
                self.assertEqual(self.numeros(kind), [1, 0])

    def test_la_pagina_ofrece_los_mismos_tipos(self):
        # un tipo que la API no conoce trae todas: mal escrito en la pagina, no fallaria nada
        lista = FRONTEND.read_text(encoding="utf-8").split("export const TIPOS = [")[1].split("]")[0]
        self.assertEqual(re.findall(r"value: '([^']+)'", lista), list(agg.TIPOS_DE_RONDA))

    # --- conteo y resultado

    def test_sin_ganador_suma_al_total_y_no_al_winrate(self):
        self.ronda(won=True)
        self.ronda(won=False)
        self.ronda(won=False)
        self.ronda(won=None)
        data = agg.find_rounds()
        self.assertEqual((data["total"], data["decided"], data["won"], data["winrate"]), (4, 3, 1, 33.3))
        self.assertEqual([f["won"] for f in data["rounds"]], [None, False, False, True])

    def test_solo_rondas_sin_ganador_no_dan_winrate(self):
        self.ronda(won=None)
        data = agg.find_rounds()
        self.assertEqual((data["total"], data["decided"], data["winrate"]), (1, 0, None))

    def test_resultado_ganada_y_perdida_dejan_fuera_la_sin_ganador(self):
        ganada = self.ronda(won=True)
        perdida = self.ronda(won=False)
        sin_ganador = self.ronda(won=None)
        self.assertEqual(self.numeros(result="ganada"), [ganada])
        self.assertEqual(self.numeros(result="perdida"), [perdida])
        for otro in (None, "", "empate"):
            with self.subTest(result=otro):
                self.assertEqual(self.numeros(result=otro), [sin_ganador, perdida, ganada])

    def test_el_resultado_se_suma_al_tipo(self):
        self.ronda(opening_kill=True, won=True)
        perdida = self.ronda(opening_kill=True, won=False)
        self.ronda(won=False)
        self.assertEqual(self.numeros("apertura-ganada", result="perdida"), [perdida])

    # --- orden y paginas

    def test_orden_de_la_mas_nueva_a_la_mas_vieja(self):
        misma_hora = datetime(2026, 9, 5, 21, 0)
        a = make_match(index=1, played_at=misma_hora)
        b = make_match(index=2, played_at=misma_hora)
        vieja = make_match(index=3, played_at=datetime(2026, 1, 1))
        for match in (b, vieja, a):
            for numero in (1, 0):
                make_round_player(make_round(match, numero))
        self.assertEqual(
            [(f["match_id"], f["number"]) for f in agg.find_rounds()["rounds"]],
            [(b.id, 1), (b.id, 0), (a.id, 1), (a.id, 0), (vieja.id, 1), (vieja.id, 0)],
        )

    def test_paginas_sin_repetir_ni_saltar(self):
        for _ in range(7):
            self.ronda()
        paginas = [self.numeros(limit=3, offset=offset) for offset in (0, 3, 6)]
        self.assertEqual(paginas, [[6, 5, 4], [3, 2, 1], [0]])

    def test_offset_pasado_el_final_da_lista_vacia_y_el_total(self):
        self.ronda()
        data = agg.find_rounds(limit=50, offset=50)
        self.assertEqual((data["total"], data["rounds"]), (1, []))

    # --- filtros y contrato

    def test_los_filtros_globales_aplican(self):
        ataque = self.ronda(side="Attack", site="1F Bar")
        defensa = self.ronda(side="Defense", site="B Church")
        otra_noche = make_match(index=1, played_at=datetime(2026, 9, 20, 21, 0))
        nueva = self.ronda(side="Attack", site="B Church", match=otra_noche)
        self.assertEqual(self.numeros(side="Defense"), [defensa])
        self.assertEqual(self.numeros(site="1F Bar"), [ataque])
        self.assertEqual(self.numeros(session="0"), [nueva])

    def test_dos_versiones_del_mapa_se_llaman_igual_en_cada_pagina(self):
        for index, map_id in enumerate((11, 22)):
            match = make_match(index=index, map_name="Consulate", map_id=map_id)
            make_round_player(make_round(match, 0))
        juntas = [f["map"] for f in agg.find_rounds()["rounds"]]
        sueltas = [agg.find_rounds(limit=1, offset=o)["rounds"][0]["map"] for o in (0, 1)]
        self.assertEqual(juntas, sueltas)
        self.assertEqual(len(set(juntas)), 2)

    def test_excluida_no_cuenta(self):
        excluida = make_match(index=1, excluded=True)
        self.ronda(match=excluida)
        propia = self.ronda()
        data = agg.find_rounds()
        self.assertEqual((data["total"], [f["number"] for f in data["rounds"]]), (1, [propia]))

    def test_consultas_constantes(self):
        self.ronda()
        with self.assertNumQueries(3):
            agg.find_rounds()
        for index in range(1, 12):
            self.ronda(match=make_match(index=index, map_name=f"Mapa {index}"))
        with self.assertNumQueries(3):
            self.assertEqual(len(agg.find_rounds()["rounds"]), 12)

    def test_api(self):
        self.ronda(kills=3, died=False, won=None, operator="Ash")
        self.ronda(kills=1)
        respuesta = self.client.get("/api/rounds/", {"kind": "tres-bajas", "limit": "abc"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json(),
            {
                "total": 1, "limit": 50, "offset": 0, "decided": 0, "won": 0, "winrate": None,
                "rounds": [{
                    "match_id": self.match.id, "number": 0, "played_at": "2026-09-01T20:00:00",
                    "slug": "club-house", "map_id": 0, "map": "Club House", "side": "Attack",
                    "site": "B Church, B Arsenal Room", "operator": "Ash", "kills": 3,
                    "died": False, "won": None,
                }],
            },
        )

    def test_api_acota_la_pagina_y_no_se_cae_con_basura(self):
        self.ronda(won=False)
        limites = {"-1": 1, "0": 1, "999": 200}
        for pedido, aplicado in limites.items():
            with self.subTest(limit=pedido):
                datos = self.client.get("/api/rounds/", {"limit": pedido, "offset": "-5"}).json()
                self.assertEqual((datos["limit"], datos["offset"], len(datos["rounds"])), (aplicado, 0, 1))
        for query in ("kind=%00", "result=%00", "kind=xx&result=yy", "offset=99999999999999999999"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get(f"/api/rounds/?{query}").status_code, 200)
        self.assertEqual(self.client.get("/api/rounds/", {"result": "ganada"}).json()["total"], 0)
        self.assertEqual(self.client.post("/api/rounds/").status_code, 405)
