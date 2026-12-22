"""Ventaja tirada en el detalle de partida (ficha 140): `max_advantage` por ronda."""

from __future__ import annotations

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from replays.analytics import aggregates as agg

from .factories import ME, make_event, make_match, make_round, make_round_player
from .test_ventaja_tirada import MATES, RIVALES


class VentajaTiradaEnDetalleTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def _ronda(self, eventos, *, won=True, side="Attack", mia=True):
        """Ronda 5v5; `eventos` es (kind, actor, target), un segundo entre cada uno."""
        rnd = make_round(self.match, self.numero, side=side, won=won)
        self.numero += 1
        rival_side = "Defense" if side == "Attack" else "Attack"
        if mia:
            make_round_player(rnd, won=bool(won))
        for nick in MATES:
            make_round_player(rnd, username=nick, is_me=False, won=bool(won))
        for nick in RIVALES:
            make_round_player(rnd, username=nick, is_me=False, team_index=1, side=rival_side,
                              won=False if won is None else not won)
        for orden, (kind, actor, target) in enumerate(eventos):
            make_event(rnd, orden, actor, target, kind=kind, clock=120.0 - orden)
        return rnd

    def _ventajas(self):
        datos = self.client.get(f"/api/matches/{self.match.pk}/").json()
        return [r["max_advantage"] for r in datos["rounds"]]

    def test_ronda_5v4_perdida_da_ventaja_uno(self):
        self._ronda([("Kill", ME, "rival0"), ("Kill", "rival1", ME)], won=False)
        self.assertEqual(self._ventajas(), [1])

    def test_ronda_que_llego_a_5v3_da_ventaja_dos(self):
        self._ronda([("Kill", ME, "rival0"), ("Kill", "mate0", "rival1"), ("Kill", "rival2", ME)],
                    won=False)
        self.assertEqual(self._ventajas(), [2])

    def test_eliminacion_ganada_sin_ventaja_previa_no_suma(self):
        # bajas intercambiadas sin quedar nunca arriba hasta el 1v1, y el clutch
        # final: la diferencia que deja al rival sin vivos no es ventaja
        eventos = []
        for mate, rival in zip(MATES, RIVALES, strict=False):
            eventos += [("Kill", rival, mate), ("Kill", ME, rival)]
        eventos.append(("Kill", ME, RIVALES[-1]))
        self._ronda(eventos, won=True)
        self.assertEqual(self._ventajas(), [0])

    def test_ronda_sin_bajas_da_null(self):
        self._ronda([], won=False)
        self.assertEqual(self._ventajas(), [None])

    def test_ronda_sin_tu_fila_da_null(self):
        self._ronda([("Kill", "mate0", "rival0"), ("Kill", "rival1", "mate0")], won=False, mia=False)
        self.assertEqual(self._ventajas(), [None])

    def test_el_detalle_coincide_con_duelos(self):
        self._ronda([("Kill", ME, "rival0")], won=True)
        self._ronda([("Kill", ME, "rival0"), ("Kill", "rival1", ME)], won=False)
        self._ronda([("Kill", ME, "rival0"), ("Kill", "mate0", "rival1"), ("Kill", "rival2", ME)],
                    won=False)
        self._ronda([("Kill", "rival0", ME)], won=False)
        datos = self.client.get(f"/api/matches/{self.match.pk}/").json()["rounds"]
        con_ventaja = [r for r in datos if (r["max_advantage"] or 0) >= 1]
        tiradas = [r for r in con_ventaja if r["my_team_won"] is False]
        duelos = agg.thrown_advantage()
        self.assertEqual((duelos["rounds"], duelos["thrown"]), (len(con_ventaja), len(tiradas)))
        self.assertEqual(
            sorted((t["match_id"], t["round"], t["advantage"]) for t in duelos["recent"]),
            sorted((self.match.pk, r["number"] + 1, r["max_advantage"]) for r in tiradas),
        )

    def test_consultas_constantes(self):
        self._ronda([("Kill", ME, "rival0")], won=True)
        url = f"/api/matches/{self.match.pk}/"
        with CaptureQueriesContext(connection) as una:
            self.client.get(url)
        self._ronda([("Kill", ME, "rival0"), ("Kill", "rival1", ME)], won=False)
        self._ronda([("Kill", "rival0", ME)], won=False)
        with CaptureQueriesContext(connection) as tres:
            self.client.get(url)
        self.assertEqual(len(una), len(tres))
