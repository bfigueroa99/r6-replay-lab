"""Cuanto ganas segun los vivos: los estados por los que paso cada ronda y cuantas ganaste."""

from __future__ import annotations

import random

from django.test import SimpleTestCase, TestCase

from replays.analytics import aggregates as agg
from replays.analytics import metrics
from replays.models import RoundPlayer

from .factories import ME, make_event, make_match, make_round, make_round_player

MATES = [f"mate{i}" for i in range(4)]
RIVALES = [f"rival{i}" for i in range(5)]
URL = "/api/duels/by-alive/"


def _baja(autor: str, victima: str | None, clock: float | None = None) -> dict:
    return {"kind": "Kill", "actor": autor, "target": victima, "clock": clock}


class RecorridoDeVivosTests(SimpleTestCase):
    def setUp(self):
        self.team_of = {ME: 0, **dict.fromkeys(MATES, 0), **dict.fromkeys(RIVALES, 1)}

    def _estados(self, eventos, equipo=0):
        return metrics.recorrido_de_vivos(eventos, self.team_of, equipo)

    def test_el_arranque_es_el_primer_estado(self):
        self.assertEqual(self._estados([]), [(5, 5)])
        self.assertEqual(self._estados([_baja(ME, "rival0", 90.0)]), [(5, 5), (5, 4)])

    def test_el_rival_ve_el_mismo_recorrido_dado_vuelta(self):
        eventos = [_baja(ME, "rival0", 90.0), _baja("rival1", ME, 80.0), _baja("rival1", "mate0", 70.0)]
        self.assertEqual(self._estados(eventos), [(5, 5), (5, 4), (4, 4), (3, 4)])
        self.assertEqual(self._estados(eventos, equipo=1), [(5, 5), (4, 5), (4, 4), (4, 3)])

    def test_un_trade_del_mismo_segundo_salta_el_5v4(self):
        eventos = [_baja(ME, "rival0", 100.0), _baja("rival1", ME, 100.0), _baja("rival1", "mate0", 80.0)]
        self.assertEqual(self._estados(eventos), [(5, 5), (4, 4), (3, 4)])

    def test_el_ultimo_reloj_se_mide_de_a_una(self):
        # tras el plant el reloj queda quieto: ya no dice que fueran simultaneas
        eventos = [_baja(ME, "rival0", 100.0), _baja(ME, "rival1", 70.0), _baja("rival2", ME, 70.0)]
        self.assertEqual(self._estados(eventos), [(5, 5), (5, 4), (5, 3), (4, 3)])

    def test_un_teamkill_y_un_abandono_restan_su_vivo(self):
        eventos = [
            _baja("mate0", "mate1", 100.0),
            {"kind": "PlayerLeave", "actor": "rival0", "target": None, "clock": 90.0},
            {"kind": "Death", "actor": "rival1", "target": None, "clock": 80.0},
        ]
        self.assertEqual(self._estados(eventos), [(5, 5), (4, 5), (4, 4), (4, 3)])

    def test_la_victima_repetida_no_resta_dos_veces(self):
        eventos = [
            _baja(ME, "rival0", 100.0),
            {"kind": "Death", "actor": "rival0", "target": None, "clock": 90.0},
            _baja(ME, None, 80.0),
            _baja(ME, "ajeno", 70.0),
        ]
        self.assertEqual(self._estados(eventos), [(5, 5), (5, 4)])

    def test_termina_cuando_un_lado_queda_sin_vivos(self):
        eventos = [_baja(ME, nick, 100.0 - i) for i, nick in enumerate(RIVALES)]
        # una baja tardia (gadget) despues de la eliminacion
        eventos.append(_baja("rival0", ME, 50.0))
        self.assertEqual(self._estados(eventos), [(5, 5), (5, 4), (5, 3), (5, 2), (5, 1)])

    def test_un_equipo_sin_jugadores_no_tiene_estados(self):
        self.assertEqual(metrics.recorrido_de_vivos([_baja(ME, "x")], {ME: 0}, 0), [])

    def test_la_ventaja_maxima_es_el_maximo_del_recorrido_sin_el_arranque(self):
        azar = random.Random(181)
        for caso in range(3000):
            mios = [f"m{i}" for i in range(azar.randint(0, 6))]
            suyos = [f"s{i}" for i in range(azar.randint(0, 6))]
            team_of = {**dict.fromkeys(mios, 0), **dict.fromkeys(suyos, 1)}
            nicks = [*mios, *suyos, "ajeno", None]
            eventos = [
                {
                    "kind": azar.choice(("Kill", "Kill", "Kill", "Death", "PlayerLeave", "Other")),
                    "actor": azar.choice(nicks), "target": azar.choice(nicks),
                    "clock": azar.choice((None, 0, 90.0, 80.0, 70.0, 60.0)),
                }
                for _ in range(azar.randint(0, 14))
            ]
            esperado = _estados_a_mano(eventos, team_of)
            self.assertEqual(metrics.recorrido_de_vivos(eventos, team_of, 0), esperado, caso)
            self.assertEqual(
                metrics.ventaja_maxima(eventos, team_of, 0),
                max((a - b for a, b in esperado[1:]), default=None),
                caso,
            )


def _estados_a_mano(eventos: list[dict], team_of: dict[str, int]) -> list[tuple[int, int]]:
    """La misma regla, mirando de a pares: el estado tras una salida se ve si la siguiente no es simultanea."""
    del_feed = [
        (e["target"] if e["kind"] == "Kill" else e["actor"], e["clock"])
        for e in eventos if e["kind"] in ("Kill", "Death", "PlayerLeave")
    ]
    ultimo = ([reloj for _, reloj in del_feed if reloj] or [None])[-1]
    salidas = []
    for nick, reloj in del_feed:
        if nick in team_of and nick not in [s[0] for s in salidas]:
            salidas.append((nick, reloj))
    estados = []
    for n in range(len(salidas) + 1):
        if 0 < n < len(salidas):
            reloj, siguiente = salidas[n - 1][1], salidas[n][1]
            if reloj and reloj == siguiente and reloj != ultimo:
                continue
        fuera = [team_of[nick] for nick, _ in salidas[:n]]
        vivos = tuple(list(team_of.values()).count(eq) - fuera.count(eq) for eq in (0, 1))
        if 0 in vivos:
            break
        estados.append(vivos)
    return estados


class GanasSegunVivosTests(TestCase):
    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def _ronda(self, bajas=(), *, won: bool | None = True, side="Attack", match=None, rivales=5):
        """Ronda 5v5 (o 5 contra `rivales`) con tu fila; `bajas` son (autor, victima), un segundo cada una."""
        rnd = make_round(match or self.match, self.numero, side=side, won=won)
        self.numero += 1
        otro = "Defense" if side == "Attack" else "Attack"
        for nick in (ME, *MATES):
            make_round_player(rnd, username=nick, is_me=nick == ME, won=bool(won))
        for nick in RIVALES[:rivales]:
            make_round_player(rnd, username=nick, is_me=False, team_index=1, side=otro, won=won is False)
        for orden, (autor, victima) in enumerate(bajas):
            make_event(rnd, orden, autor, victima, clock=120.0 - orden)
        return rnd

    @staticmethod
    def _celdas(data: dict) -> dict[tuple[int, int], tuple]:
        return {(e["allies"], e["enemies"]): (e["rounds"], e["won"], e["winrate"]) for e in data["states"]}

    def test_una_ronda_contada_a_mano(self):
        self._ronda([("rival0", ME), (MATES[0], "rival0"), (MATES[0], "rival1")])
        data = self.client.get(URL).json()
        self.assertEqual(data["rounds"], 1)
        self.assertEqual(data["states"], [
            {"allies": a, "enemies": b, "rounds": 1, "won": 1, "winrate": 100.0}
            for a, b in ((5, 5), (4, 5), (4, 4), (4, 3))
        ])

    def test_junta_rondas_ganadas_y_perdidas_en_la_misma_celda(self):
        self._ronda([(ME, "rival0")], won=True)
        self._ronda([(ME, "rival0")], won=False)
        self._ronda([(ME, "rival0"), ("rival1", ME)], won=False)
        data = agg.win_by_alive()
        self.assertEqual(self._celdas(data), {(5, 5): (3, 1, 33.3), (5, 4): (3, 1, 33.3), (4, 4): (1, 0, 0.0)})
        # rondas distintas, no la suma de las celdas
        self.assertEqual(data["rounds"], 3)

    def test_por_lado_suma_el_total(self):
        self._ronda([(ME, "rival0")], side="Attack")
        self._ronda([(ME, "rival0")], side="Defense", won=False)
        self._ronda([("rival0", ME)], side="Defense")
        data = agg.win_by_alive()
        self.assertEqual([(s["side"], s["rounds"]) for s in data["sides"]], [("Attack", 1), ("Defense", 2)])
        ataque, defensa = (self._celdas(s) for s in data["sides"])
        self.assertEqual(ataque, {(5, 5): (1, 1, 100.0), (5, 4): (1, 1, 100.0)})
        self.assertEqual(defensa, {(5, 5): (2, 1, 50.0), (5, 4): (1, 0, 0.0), (4, 5): (1, 1, 100.0)})
        for estado, (rondas, ganadas, _) in self._celdas(data).items():
            lados = [lado[estado] for lado in (ataque, defensa) if estado in lado]
            self.assertEqual((rondas, ganadas), (sum(x[0] for x in lados), sum(x[1] for x in lados)))

    def test_un_lado_sin_rondas_no_va(self):
        self._ronda(side="Defense")
        self.assertEqual([s["side"] for s in agg.win_by_alive()["sides"]], ["Defense"])

    def test_una_fila_sin_lado_solo_va_al_total(self):
        rnd = self._ronda()
        RoundPlayer.objects.filter(round=rnd, is_me=True).update(side="")
        data = agg.win_by_alive()
        self.assertEqual((data["rounds"], data["sides"]), (1, []))

    def test_sin_ganador_no_entra(self):
        self._ronda([(ME, "rival0")], won=None)
        self.assertEqual(agg.win_by_alive(), {"rounds": 0, "states": [], "sides": []})

    def test_todas_las_rondas_completas_pasan_por_5v5(self):
        self._ronda()
        self._ronda([("rival0", ME)], won=False)
        self._ronda([(ME, "rival0")], rivales=4)
        data = agg.win_by_alive()
        self.assertEqual(data["rounds"], 3)
        celdas = self._celdas(data)
        self.assertEqual(celdas[5, 5][0], 2)
        # el arranque en 5v4 cuenta, tambien si nadie cae
        self.assertEqual((celdas[5, 4][0], celdas[5, 3][0]), (1, 1))

    def test_los_vivos_son_los_de_tu_equipo_aunque_seas_el_equipo_1(self):
        rnd = self._ronda([("rival0", ME)])
        for fila in RoundPlayer.objects.filter(round=rnd):
            RoundPlayer.objects.filter(pk=fila.pk).update(team_index=1 - fila.team_index)
        self.assertEqual(set(self._celdas(agg.win_by_alive())), {(5, 5), (4, 5)})

    def test_un_abandono_del_feed_resta_su_vivo_en_la_api(self):
        rnd = self._ronda([(ME, "rival0")])
        make_event(rnd, 1, "mate0", kind="PlayerLeave", clock=90.0)
        self.assertEqual(set(self._celdas(self.client.get(URL).json())), {(5, 5), (5, 4), (4, 4)})

    def test_los_filtros_globales_aplican(self):
        oregon = make_match(map_name="Oregon", index=3)
        self._ronda([(ME, "rival0")])
        self._ronda([("rival0", ME)], match=oregon, side="Defense")
        for filtro in ({"map": "oregon"}, {"side": "Defense"}):
            with self.subTest(filtro=filtro):
                data = self.client.get(URL, filtro).json()
                self.assertEqual(data["rounds"], 1)
                self.assertEqual(set(self._celdas(data)), {(5, 5), (4, 5)})

    def test_una_excluida_no_entra(self):
        self._ronda([(ME, "rival0")], match=make_match(index=5, excluded=True))
        self.assertEqual(agg.win_by_alive()["rounds"], 0)

    def test_consultas_constantes(self):
        self._ronda([(ME, "rival0")])
        with self.assertNumQueries(3):
            agg.win_by_alive()
        for _ in range(19):
            self._ronda([(ME, "rival0"), ("rival1", ME)])
        with self.assertNumQueries(3):
            agg.win_by_alive()
