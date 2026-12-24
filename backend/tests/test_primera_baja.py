"""Que hace tu equipo con la primera baja, por mapa y lado (ficha 160)."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.models import Event

from .factories import ME, make_event, make_match, make_round, make_round_player


class PrimeraBajaTests(TestCase):
    def _ronda(self, match, numero, *bajas, side="Attack", won=True, **campos):
        """Una ronda con tu, un companero (`amigo`) y un rival; `bajas` son (autor, victima)."""
        ronda = make_round(match, numero, side=side, won=won, **campos)
        otro = "Defense" if side == "Attack" else "Attack"
        # la columna no admite nulo: sin ganador el import guarda False
        gano = bool(won)
        make_round_player(ronda, won=gano)
        make_round_player(ronda, username="amigo", is_me=False, won=gano)
        make_round_player(ronda, username="rival", is_me=False, side=otro, team_index=1, won=not gano)
        for orden, (autor, victima) in enumerate(bajas):
            make_event(ronda, orden, autor, victima, clock=170.0 - orden)
        return ronda

    def _lado(self, datos, side="Attack"):
        return next(f for f in datos["sides"] if f["side"] == side)

    def test_abres_tu_un_companero_y_un_rival(self):
        match = make_match(map_name="Bank")
        self._ronda(match, 0, (ME, "rival"), won=True)
        self._ronda(match, 1, ("amigo", "rival"), won=False)
        self._ronda(match, 2, ("rival", "amigo"), won=True)
        datos = agg.first_kill_by_map()
        esperado = {
            "side": "Attack", "rounds": 3,
            "team_rounds": 2, "team_won": 1, "team_winrate": 50.0, "team_low": True,
            "rival_rounds": 1, "rival_won": 1, "rival_winrate": 100.0, "rival_low": True,
        }
        self.assertEqual(datos["sides"], [esperado])
        self.assertEqual(datos["maps"], [{"slug": "bank", "map_id": 0, "map": "Bank", **esperado}])
        self.assertEqual(datos["apart"], {"no_winner": 0, "no_kills": 0, "other": 0})

    def test_un_grupo_sin_rondas_no_tiene_winrate_ni_aviso(self):
        self._ronda(make_match(), 0, (ME, "rival"))
        fila = agg.first_kill_by_map()["maps"][0]
        self.assertEqual((fila["rival_rounds"], fila["rival_winrate"], fila["rival_low"]), (0, None, False))

    def test_teamkill_muerte_sin_autor_y_ronda_sin_bajas_van_aparte(self):
        match = make_match()
        self._ronda(match, 0, ("amigo", ME), ("rival", "amigo"))
        muerte = self._ronda(match, 1)
        make_event(muerte, 0, "rival", kind=Event.DEATH)
        make_event(muerte, 1, ME, "rival", clock=100.0)
        self._ronda(match, 2, ("fantasma", "rival"))
        self._ronda(match, 3, ("", "rival"))
        self._ronda(match, 4)
        datos = agg.first_kill_by_map()
        self.assertEqual(datos["apart"], {"no_winner": 0, "no_kills": 1, "other": 4})
        self.assertEqual((datos["sides"], datos["maps"]), ([], []))

    def test_un_abandono_no_es_la_primera_baja(self):
        ronda = self._ronda(make_match(), 0)
        make_event(ronda, 0, "rival", kind="PlayerLeave")
        make_event(ronda, 1, ME, "rival", clock=100.0)
        self.assertEqual(self._lado(agg.first_kill_by_map())["team_rounds"], 1)

    def test_la_primera_baja_es_la_de_menor_order(self):
        ronda = self._ronda(make_match(), 0)
        make_event(ronda, 5, ME, "rival", clock=100.0)
        make_event(ronda, 2, "rival", "amigo", clock=150.0)
        fila = self._lado(agg.first_kill_by_map())
        self.assertEqual((fila["team_rounds"], fila["rival_rounds"]), (0, 1))

    def test_el_equipo_se_lee_en_cada_ronda(self):
        # `otro` fue companero en una partida y rival en la siguiente
        for index, equipo in enumerate((0, 1)):
            ronda = make_round(make_match(index=index), 0)
            make_round_player(ronda)
            make_round_player(ronda, username="otro", is_me=False, team_index=equipo)
            make_round_player(ronda, username="tercero", is_me=False, team_index=1 - equipo)
            make_event(ronda, 0, "otro", "tercero")
        fila = self._lado(agg.first_kill_by_map())
        self.assertEqual((fila["team_rounds"], fila["rival_rounds"]), (1, 1))

    def test_tu_equipo_es_el_de_tu_fila(self):
        # `Match.my_team_index` dice 0 y tu fila 1: manda tu fila
        ronda = make_round(make_match(), 0)
        make_round_player(ronda, team_index=1)
        make_round_player(ronda, username="rival", is_me=False, team_index=0)
        make_event(ronda, 0, ME, "rival")
        self.assertEqual(self._lado(agg.first_kill_by_map())["team_rounds"], 1)

    def test_una_ronda_sin_ganador_no_entra_al_winrate(self):
        match = make_match()
        self._ronda(match, 0, (ME, "rival"), won=True)
        self._ronda(match, 1, (ME, "rival"), won=None)
        # sin ganador y sin bajas: va a un solo cajon
        self._ronda(match, 2, won=None)
        datos = agg.first_kill_by_map()
        fila = self._lado(datos)
        self.assertEqual((fila["rounds"], fila["team_winrate"]), (1, 100.0))
        self.assertEqual(datos["apart"], {"no_winner": 2, "no_kills": 0, "other": 0})

    def test_una_ronda_sin_lado_no_entra_a_nada(self):
        self._ronda(make_match(), 0, (ME, "rival"), side="")
        datos = agg.first_kill_by_map()
        self.assertEqual((datos["sides"], datos["maps"]), ([], []))
        self.assertEqual(sum(datos["apart"].values()), 0)

    def test_el_total_del_lado_suma_conteos(self):
        # Bank 1 de 1 y Villa 0 de 3: juntas 25 %, y el promedio de mapas daria 50 %
        self._ronda(make_match(map_name="Bank"), 0, (ME, "rival"), won=True)
        villa = make_match(map_name="Villa", index=1)
        for numero in range(3):
            self._ronda(villa, numero, (ME, "rival"), won=False)
        datos = agg.first_kill_by_map()
        self.assertEqual([(f["map"], f["rounds"]) for f in datos["maps"]], [("Villa", 3), ("Bank", 1)])
        fila = self._lado(datos)
        self.assertEqual((fila["team_rounds"], fila["team_won"], fila["team_winrate"]), (4, 1, 25.0))

    def test_dos_versiones_del_mapa_no_se_mezclan(self):
        for index, map_id in enumerate((2609221242, 418126004176)):
            self._ronda(make_match(map_name="Consulate", map_id=map_id, index=index), 0, (ME, "rival"))
        self.assertEqual(
            {f["map"] for f in agg.first_kill_by_map()["maps"]}, {"Consulate (Y7)", "Consulate (Y10)"}
        )

    def test_filtros_de_lado_y_de_mapa(self):
        bank = make_match(map_name="Bank")
        self._ronda(bank, 0, (ME, "rival"), side="Attack")
        self._ronda(bank, 1, ("rival", ME), side="Defense")
        self._ronda(make_match(map_name="Villa", index=1), 0, side="Defense")
        datos = agg.first_kill_by_map(side="Defense")
        self.assertEqual([f["side"] for f in datos["sides"]], ["Defense"])
        self.assertEqual(datos["apart"]["no_kills"], 1)
        datos = agg.first_kill_by_map(map="bank")
        self.assertEqual([f["side"] for f in datos["sides"]], ["Attack", "Defense"])
        self.assertEqual(datos["apart"]["no_kills"], 0)

    def test_14_rondas_avisan_y_15_no(self):
        match = make_match()
        for numero in range(14):
            self._ronda(match, numero, (ME, "rival"))
        self._ronda(match, 14, ("rival", ME))
        # la fila ya tiene 15 rondas, pero el grupo 14: el aviso es del grupo
        fila = self._lado(agg.first_kill_by_map())
        self.assertEqual((fila["rounds"], fila["team_low"]), (15, True))
        self._ronda(match, 15, (ME, "rival"))
        self.assertFalse(self._lado(agg.first_kill_by_map())["team_low"])

    def test_consultas_constantes(self):
        self._ronda(make_match(), 0, (ME, "rival"))
        with self.assertNumQueries(3):
            agg.first_kill_by_map()
        for index in range(1, 4):
            match = make_match(map_name=f"Mapa {index}", index=index)
            for numero in range(3):
                self._ronda(match, numero, ("rival", ME), side="Defense")
        with self.assertNumQueries(3):
            self.assertEqual(len(agg.first_kill_by_map()["maps"]), 4)

    def test_base_vacia(self):
        response = self.client.get("/api/rounds/first-kill/?side=Attack&until=foo")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "min_rounds": 15, "sides": [], "maps": [],
            "apart": {"no_winner": 0, "no_kills": 0, "other": 0},
        })
