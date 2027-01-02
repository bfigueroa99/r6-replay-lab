"""Una ronda sin ganador no entra al winrate (ficha 191).

La regla es una sola: winrate = ganadas / rondas con ganador. Como en
`test_excluir_partida.py`, la red principal no afirma valores sueltos: agrega
rondas sin ganador, guarda todas las respuestas, las borra y exige el mismo
winrate en cada fila. Una ruta nueva entra sola por `COMPARADAS`.

Esa comparacion no ve cuatro cuentas (revertidas de a una, sigue verde): cada
una tiene su test directo mas abajo.
"""

from __future__ import annotations

import csv
import io
from datetime import datetime

from django.test import TestCase
from django.urls import reverse

from replays.analytics import aggregates as agg
from replays.models import Match, Round, RoundPlayer

from .factories import ME, make_event, make_match, make_round, make_round_player
from .test_excluir_partida import COMPARADAS, _ConPartidaX

#: Campos que nombran una fila. El mapa va por `map_id` y no por la etiqueta.
_IDENTIDAD = (
    "id", "match_id", "player_id", "map_id", "slug", "site", "spawn", "operator", "side", "key",
    "day", "start", "position", "round_number", "hour_from", "weekday", "half", "previous",
    "score_state", "match_point", "opener", "closer", "group", "gamemode", "season", "length",
    "allies", "enemies", "state", "streak", "diff", "margin",
)

#: Son de duelos y no de rondas: una apertura sin ganador de ronda cuenta igual.
_DE_DUELOS = {"opening_winrate"}


def _identidad(fila: dict) -> tuple:
    # en las filas de Progreso `previous` es el valor de antes, no un nombre
    nombres = [c for c in _IDENTIDAD if not (c == "previous" and "key" in fila)]
    return tuple((c, str(fila[c])) for c in nombres if fila.get(c) is not None)


def _winrates(nodo, camino: tuple = ()) -> dict[tuple, object]:
    """Todo winrate de la respuesta, con el camino de claves que lo nombra."""
    salida: dict[tuple, object] = {}
    if isinstance(nodo, dict):
        for clave, valor in nodo.items():
            if "winrate" in clave and clave not in _DE_DUELOS and not isinstance(valor, (dict, list)):
                salida[(*camino, clave)] = valor
            else:
                salida.update(_winrates(valor, (*camino, clave)))
        # las filas de Progreso y las senales del Coach dicen la metrica en un campo
        if "winrate" in (nodo.get("key"), nodo.get("metric")):
            for clave in ("current", "previous", "delta", "noise", "value", "baseline"):
                if clave in nodo:
                    salida[(*camino, clave)] = nodo[clave]
        elif "current_winrate" in nodo:
            salida.update({(*camino, c): nodo[c] for c in ("delta", "noise")})
    elif isinstance(nodo, list):
        vistas = set()
        for hijo in nodo:
            if not isinstance(hijo, (dict, list)):
                continue
            quien = _identidad(hijo) if isinstance(hijo, dict) else ()
            propios = _winrates(hijo, (*camino, quien))
            if not propios:
                continue
            # dos filas con el mismo nombre se taparian y el test miraria una sola
            assert quien and quien not in vistas, f"fila sin identidad propia en {camino}: {hijo}"
            vistas.add(quien)
            salida.update(propios)
    return salida


class _ConRondasSinGanador(_ConPartidaX):
    def _agregar_sin_ganador(self, match: Match, *, con_trade: bool) -> list[int]:
        """Cuatro rondas sin ganador al final: por lado, una apertura ganada y una perdida.

        Al final para no cambiar cual es la ronda anterior de ninguna; sin
        eventos y solo con gente que ya esta en la partida, para no mover
        duelos ni companeros habituales.
        """
        numero = match.rounds.order_by("-number").first().number + 1
        gente = {
            (rp.username, rp.team_index)
            for rp in RoundPlayer.objects.filter(round__match=match, is_me=False)
        }
        base = match.rounds.first()
        ids = []
        for i in range(4):
            lado = "Attack" if i < 2 else "Defense"
            abre = i % 2 == 0
            rnd = make_round(match, numero + i, side=lado, site=base.site, won=None)
            mia = make_round_player(
                rnd, won=False, kills=0, operator="Zofia" if lado == "Attack" else "Mute",
                opening_kill=abre, opening_death=not abre, was_traded=con_trade,
            )
            if abre and con_trade:
                RoundPlayer.objects.filter(pk=mia.pk).update(opening_kill_traded=True)
            for nombre, equipo in sorted(gente):
                make_round_player(
                    rnd, username=nombre, is_me=False, team_index=equipo, won=False, kills=0,
                    died=False, side=lado if equipo == 0 else ("Defense" if lado == "Attack" else "Attack"),
                )
            ids.append(rnd.pk)
        return ids

    def _rutas(self) -> dict[str, str]:
        rutas = super()._rutas()
        rutas["compare rest"] = "/api/compare/?against=rest&n=2"
        for pk in Match.objects.values_list("pk", flat=True):
            rutas[f"match {pk}"] = f"/api/matches/{pk}/"
        # las clasificadas que la otra red no pide, y las que vengan
        pedidas = {nombre.split()[0] for nombre in rutas} | {"export", "player-detail"}
        for nombre in sorted(COMPARADAS - pedidas):
            rutas[nombre] = reverse(f"api:{nombre}")
        return rutas

    def _todo(self) -> dict[tuple, object]:
        salida = _winrates(self._capturar())
        for tabla, texto in self._capturar_csv().items():
            salida.update(_winrates(list(csv.DictReader(io.StringIO(texto))), ("csv", tabla)))
        return salida


class RondaSinGanadorFueraDelWinrateTests(_ConRondasSinGanador):
    def test_ningun_winrate_cuenta_las_rondas_sin_ganador(self):
        agregadas = []
        for i, match in enumerate(Match.objects.order_by("played_at")):
            agregadas += self._agregar_sin_ganador(match, con_trade=i % 2 == 1)
        con = self._todo()
        Round.objects.filter(pk__in=agregadas).delete()
        sin = self._todo()

        # las filas que solo salen con las agregadas (un minimo de muestra, la
        # ronda 9) no tienen contra que compararse
        comunes = con.keys() & sin.keys()
        distintos = [f"{c}: {con[c]} != {sin[c]}" for c in comunes if con[c] != sin[c]]
        self.assertEqual(len(distintos), 0, "\n".join(sorted(distintos)[:20]))
        # que no pase por vacio
        self.assertGreater(sum(1 for c in comunes if sin[c] not in (None, "")), 400)

    def test_sin_ninguna_ronda_con_ganador_el_winrate_queda_vacio(self):
        Round.objects.update(my_team_won=None)
        RoundPlayer.objects.update(won=False)
        # sin esto un winrate de partida en 0 % seria legitimo
        Match.objects.update(won=None)
        todo = self._todo()
        self.assertGreater(len(todo), 400)
        self.assertEqual([c for c, v in todo.items() if v in (0, "0.0")], [])
        for camino in (("overview", "overall"), ("overview", "attack"), ("duels", "faced", "base")):
            self.assertIsNone(todo[(*camino, "winrate")], camino)
        self.assertEqual(
            {v for c, v in todo.items() if c[0] in ("trends", "positioning", "operators")},
            {None},
        )

    def test_los_csv_con_winrate_de_rondas_cierran_con_rounds_decided(self):
        """La ultima, para no correr las columnas de quien lo lee por posicion."""
        cabeceras = {t: texto.splitlines()[0].split(",") for t, texto in self._capturar_csv().items()}
        con_la_columna = {t for t, cabecera in cabeceras.items() if "rounds_decided" in cabecera}
        self.assertEqual(con_la_columna, {
            "maps", "sites", "spawns", "operators", "rounds", "days", "matches", "sessions",
            "session_positions", "teammates", "faced_operators",
        })
        for tabla in con_la_columna:
            self.assertEqual(cabeceras[tabla][-1], "rounds_decided", tabla)
            self.assertFalse([c for c in cabeceras[tabla] if c.startswith("opening_") and c.endswith("_decided")])

    def test_lo_demas_sigue_sobre_todas_las_rondas(self):
        antes = self.client.get("/api/overview/").json()["overall"]
        for match in Match.objects.all():
            self._agregar_sin_ganador(match, con_trade=False)
        despues = self.client.get("/api/overview/").json()["overall"]
        n = 4 * Match.objects.count()
        rondas = antes["rounds"] + n
        self.assertEqual(despues["rounds"], rondas)
        self.assertEqual(despues["rounds_decided"], antes["rounds"])
        self.assertEqual(despues["rounds_won"], antes["rounds_won"])
        self.assertEqual(despues["opening_kills"], antes["opening_kills"] + n // 2)
        self.assertEqual(despues["opening_deaths"], antes["opening_deaths"] + n // 2)
        self.assertEqual(despues["opening_kills_clean"], antes["opening_kills_clean"] + n // 2)
        self.assertEqual(despues["kpr"], round(antes["kills"] / rondas, 2))
        self.assertEqual(despues["kst_pct"], round(antes["kst_rounds"] / rondas * 100, 1))
        self.assertEqual(despues["survival_pct"], round(antes["survived"] / rondas * 100, 1))


class CuentasQueLaRedNoVeTests(TestCase):
    """Las cuatro cuentas que `test_ningun_winrate_...` no distingue."""

    def setUp(self):
        self.match = make_match()
        self.numero = 0

    def _rondas(self, resultados, *, match=None, **mia) -> list[Round]:
        salida = []
        for won in resultados:
            rnd = make_round(match or self.match, self.numero, won=won)
            self.numero += 1
            make_round_player(rnd, won=bool(won), **mia)
            salida.append(rnd)
        return salida

    def test_mejor_dia_pide_veinte_rondas_con_ganador(self):
        self._rondas([True] * 15 + [False] * 4 + [None] * 5)
        self.assertIsNone(agg.personal_records()["best_day"])
        self._rondas([False])
        self.assertEqual(
            agg.personal_records()["best_day"],
            {"day": "2026-09-01", "value": 75.0, "rounds": 25, "rounds_decided": 20,
             "rounds_won": 15},
        )
        # el orden tambien: 70 % de 20 no le gana, aunque sobre todas las rondas si
        otro = make_match(index=1, map_name="Bank", played_at=datetime(2026, 9, 2, 20))
        self._rondas([True] * 14 + [False] * 6, match=otro)
        self.assertEqual(agg.personal_records()["best_day"]["day"], "2026-09-01")

    def test_teamkills_divide_por_rondas_con_ganador(self):
        con = self._rondas([True, False, None])
        for rnd in con:
            make_round_player(rnd, username="amigo", is_me=False, won=False)
            make_event(rnd, 0, ME, "amigo")
        self._rondas([True, True, False, None])
        tk = agg.teamkills()
        self.assertEqual((tk["rounds_with"], tk["rounds_without"]), (3, 4))
        self.assertEqual((tk["winrate_with"], tk["winrate_without"]), (50.0, 66.7))

    def test_contra_un_operador_divide_por_rondas_con_ganador(self):
        for rnd in self._rondas([True, False, None]):
            make_round_player(rnd, username="rival", is_me=False, team_index=1, won=False,
                              operator="Mira")
        self._rondas([True, True, None])
        datos = agg.rounds_vs_operator(min_rounds=3)
        self.assertEqual(
            {c: datos["base"][c] for c in ("rounds", "rounds_decided", "rounds_won", "winrate")},
            {"rounds": 6, "rounds_decided": 4, "rounds_won": 3, "winrate": 75.0},
        )
        [mira] = datos["operators"]
        self.assertEqual(
            {c: mira[c] for c in ("rounds", "rounds_decided", "rounds_won", "winrate",
                                  "winrate_delta")},
            {"rounds": 3, "rounds_decided": 2, "rounds_won": 1, "winrate": 50.0,
             "winrate_delta": -25.0},
        )

    def test_la_banda_de_un_corte_usa_las_rondas_con_ganador(self):
        nueva = make_match(index=1)
        self._rondas([True] * 5 + [False] * 5 + [None] * 10)
        self._rondas([True] * 6 + [False] * 4 + [None] * 10, match=nueva)
        datos = agg.compare_periods(n=1)
        esperado = agg._ruido(60.0, 10, 50.0, 10)
        [mapa] = datos["by_map"]
        [operador] = datos["by_operator"]
        self.assertEqual((mapa["current_winrate"], mapa["noise"]), (60.0, esperado))
        self.assertEqual(operador["noise"], esperado)
        total = next(m for m in datos["metrics"] if m["key"] == "winrate")
        self.assertEqual(total["noise"], esperado)
