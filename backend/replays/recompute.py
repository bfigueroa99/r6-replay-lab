"""Recalculo de quien gano, bajas, trades, quien te venga, clutch y 1vX, sin reparsear.

Los trades se guardan calculados al importar, asi que cambiar
`TRADE_WINDOW_SECONDS` no mueve nada por si solo. `clutch_vs` y `clutch_kills`
tambien se rehacen aca: las partidas importadas antes de que existieran las
columnas las tienen en 0. `one_vx` se rehace porque quien se fue (`PlayerLeave`) ya no
cuenta como vivo (ficha 69) ni un teamkill como baja (ficha 171). Todo lo que hace falta para rehacer el calculo esta en la
base: los eventos con su reloj y los jugadores con su equipo. No hay que abrir
un solo `.rec`.

Tambien rehace `Match.won` con la regla del tipo de partida: una partida
importada con un `.rec` faltante pudo quedar como victoria o derrota con un
marcador que la regla no cierra. Marcador, tipo y version estan en `Match`.

Y rehace quien gano cada ronda desde Y9S4 (ficha 192): antes, una ronda que el
replay no decide quedaba con un ganador supuesto. Con los dos marcadores, los
roles y el feed guardados se repite la regla del parser (`pydissect.ganador`);
la que no los tiene no se toca. Limite: un plant completo sin autor importado
antes de la ficha 192 no dejo rastro en la base, y ahi un ataque muerto entero
le da la ronda a la defensa; lo corrige `import_replays --force`.

Quien te venga (`avenged_me`, `alive_not_avenged_me`) depende de la ventana:
sale del vengador que marca `annotate_trades`, asi que se rehace junto con
`was_traded` y los dos se mueven igual.

Las reglas no se reimplementan aca: se llama a las mismas
`metrics.bajas_a_rivales`, `metrics.annotate_trades` (tambien marca la
apertura devuelta y el vengador), `metrics.quien_te_venga`, `metrics.clutch_vs`,
`metrics.clutch_kills`, `metrics.one_vx`, `metrics.cierre`, `pydissect.ganador`,
`ingest.avisos_de_ganador` y `reglas_partida.resultado` que usa el import. Duplicarlas significaria numeros distintos segun por donde pasaste.
"""

from __future__ import annotations

from dataclasses import dataclass

from django.db import transaction

from pydissect import ganador
from pydissect.constants import Y9S4

from .analytics.metrics import (
    BOMB_MODE,
    DEATH,
    KILL,
    annotate_trades,
    bajas_a_rivales,
    cierre,
    clutch_kills,
    clutch_vs,
    equipo_ganador,
    one_vx,
    quien_te_venga,
    trade_window,
)
from .analytics.reglas_partida import regla_para, resultado
from .ingest import SIN_MARCADOR, avisos_de_ganador
from .models import Event, Match, Round, RoundPlayer

PLANT_COMPLETE = "DefuserPlantComplete"
#: Con cualquiera de estos hubo plant: desactivar empieza con la bomba plantada.
HUBO_PLANT = (PLANT_COMPLETE, "DefuserDisableStart", "DefuserDisableComplete")

#: Campos que se recalculan: el resultado, las bajas, los que dependen de la ventana de trade (con la
#: apertura devuelta y quien te venga) y el clutch.
CAMPOS = (
    "kills", "headshots", "was_traded", "trade_kills", "untraded_death", "kst", "clutch_vs",
    "one_vx", "opening_kill_traded", "clutch_kills", "avenged_me", "alive_not_avenged_me", "won",
)

#: Lo que rehace quien gano, en la ronda.
CAMPOS_RONDA = ("my_team_won", "win_condition", "win_condition_certain", "possible_plant", "teams")


@dataclass
class RecomputeResult:
    rounds: int = 0
    players_changed: int = 0
    events_changed: int = 0
    matches_changed: int = 0
    #: Rondas a las que les cambia el ganador, la condicion o el posible plant.
    winners_changed: int = 0
    #: Partidas a las que les cambian los avisos.
    warnings_changed: int = 0
    #: Rondas que quedan sin ganador, cambien o no.
    without_winner: int = 0

    @property
    def changed(self) -> bool:
        return bool(
            self.players_changed
            or self.events_changed
            or self.matches_changed
            or self.winners_changed
            or self.warnings_changed
        )


#: Por (partida, numero de ronda): marcador inicial y equipos.
Arranques = dict[tuple[int, int], tuple[list, list]]


def _nombres(teams: list[dict]) -> list[str]:
    return [t.get("name", "") for t in teams]


def _origen_rehecho(
    rnd: Round, jugadores: list[RoundPlayer], eventos: list[Event], arranques: Arranques
) -> tuple[int | None, str]:
    """Quien gano y de donde sale, o origen vacio si a la ronda le falta con que saberlo.

    El mismo orden que el import: marcador, feed, ronda siguiente.
    """
    antes, despues, teams = rnd.score_before, rnd.score_after, rnd.teams
    completa = all(len(x or []) == 2 for x in (antes, despues, teams))
    if rnd.match.code_version < Y9S4 or not completa or any("won" not in t for t in teams):
        return None, ""

    winner = ganador.por_marcador(antes, despues)
    if winner is not None:
        return winner, "score"

    if rnd.match.gamemode == BOMB_MODE:
        muertos = {e.target_name for e in eventos if e.kind == KILL}
        muertos |= {e.actor_name for e in eventos if e.kind == DEATH}
        winner = ganador.por_eliminacion(
            [(p.username, p.team_index) for p in jugadores],
            muertos,
            [t.get("role", "") for t in teams],
            any(e.kind in HUBO_PLANT for e in eventos),
        )
        if winner is not None:
            return winner, "feed"

    inicial, equipos = arranques.get((rnd.match_id, rnd.number + 1), ([], []))
    if len(inicial) == 2 and _nombres(equipos) == _nombres(teams):
        winner = ganador.por_ronda_siguiente(antes, inicial)
        if winner is not None:
            return winner, "next"
    return None, "unknown"


def _mi_equipo(rnd: Round) -> int:
    mio = next((i for i, t in enumerate(rnd.teams or []) if t.get("mine")), None)
    return rnd.match.my_team_index if mio is None else mio


def _ganador_guardado(rnd: Round) -> int | None:
    """Quien gano una ronda que no se rehace, para su 1vX.

    Sale de `Round.teams`; si ahi no esta, de `my_team_won`, que es lo que
    muestra la app.
    """
    guardado = equipo_ganador(rnd.teams)
    if guardado is not None or rnd.my_team_won is None:
        return guardado
    mio = _mi_equipo(rnd)
    return mio if rnd.my_team_won else mio ^ 1


def _rehacer_resultado(rnd: Round, winner: int | None, jugadores: list[RoundPlayer]) -> bool:
    """Deja en la ronda lo que guardaria el import con ese ganador. `True` si cambio."""
    teams = [{**t, "won": i == winner} for i, t in enumerate(rnd.teams)]
    condicion, certera, plant = cierre(
        winner,
        [(p.team_index, p.died) for p in jugadores],
        rnd.clock_end,
        rnd.match.gamemode == BOMB_MODE,
    )
    nuevo = {
        "my_team_won": None if winner is None else winner == _mi_equipo(rnd),
        "win_condition": condicion,
        "win_condition_certain": certera,
        "possible_plant": plant,
        "teams": teams,
    }
    cambio = any(getattr(rnd, campo) != nuevo[campo] for campo in CAMPOS_RONDA)
    for campo in CAMPOS_RONDA:
        setattr(rnd, campo, nuevo[campo])
    return cambio


def _recompute_round(
    rnd: Round,
    jugadores: list[RoundPlayer],
    eventos: list[Event],
    window: float,
    dry_run: bool,
    *,
    rehecha: bool,
) -> tuple[int, int]:
    if not jugadores:
        return 0, 0

    team_of = {p.username: p.team_index for p in jugadores}
    metrics = {
        p.username: {
            "kills": p.kills,
            "died": p.died,
            "survived": p.survived,
            "opening_kill": p.opening_kill,
            "was_traded": p.was_traded,
            "trade_kills": p.trade_kills,
            "avenged_me": False,
            "alive_not_avenged_me": False,
            # sin rehacer el ganador, el resultado de la fila queda como estaba
            "won": p.won,
        }
        for p in jugadores
    }
    # `kill_events` son los mismos dicts de `planos`: asi el `traded_by` que deja
    # `annotate_trades` lo ve `quien_te_venga`. Los dos salen de `eventos` ya
    # ordenado, que es lo que sostiene el `zip(strict=True)` de abajo.
    planos = [
        {
            "kind": e.kind, "actor": e.actor_name, "target": e.target_name,
            "headshot": e.headshot, "clock": e.clock, "traded": e.traded,
        }
        for e in eventos
    ]
    kill_events = [p for p in planos if p["kind"] == KILL]
    # antes de los trades: `kst` sale de `kills`
    for nick, bajas in bajas_a_rivales(planos, team_of).items():
        metrics[nick].update(bajas)

    annotate_trades(kill_events, team_of, metrics, window)
    yo = next((p.username for p in jugadores if p.is_me), None)
    for nick, valor in quien_te_venga(planos, team_of, yo).items():
        metrics[nick]["avenged_me"] = valor == "avenged"
        metrics[nick]["alive_not_avenged_me"] = valor == "alive_not"
    clutch = clutch_vs(planos, team_of)
    for nick, vs in clutch.items():
        metrics[nick]["clutch_vs"] = vs
    for nick, k in clutch_kills(planos, team_of).items():
        metrics[nick]["clutch_kills"] = k
    winner = equipo_ganador(rnd.teams) if rehecha else _ganador_guardado(rnd)
    for nick, vx in one_vx(planos, team_of, winner).items():
        metrics[nick]["one_vx"] = vx
    if rehecha:
        for nick, equipo in team_of.items():
            metrics[nick]["won"] = winner is not None and equipo == winner

    cambiados = []
    for p in jugadores:
        nuevo = metrics[p.username]
        if any(getattr(p, campo) != nuevo[campo] for campo in CAMPOS):
            for campo in CAMPOS:
                setattr(p, campo, nuevo[campo])
            cambiados.append(p)

    eventos_kill = [e for e in eventos if e.kind == KILL]
    eventos_cambiados = [
        evento
        for evento, calculado in zip(eventos_kill, kill_events, strict=True)
        if evento.traded != calculado["traded"]
    ]
    for evento, calculado in zip(eventos_kill, kill_events, strict=True):
        evento.traded = calculado["traded"]

    if not dry_run:
        if cambiados:
            RoundPlayer.objects.bulk_update(cambiados, list(CAMPOS))
        if eventos_cambiados:
            Event.objects.bulk_update(eventos_cambiados, ["traded"])

    return len(cambiados), len(eventos_cambiados)


def _recompute_resultados(dry_run: bool) -> int:
    partidas = Match.objects.only(
        "id", "match_type", "code_version", "my_score", "opponent_score", "won"
    )
    cambiadas = []
    for m in partidas.iterator(chunk_size=500):
        won = resultado(m.my_score, m.opponent_score, regla_para(m.match_type, m.code_version))
        if won != m.won:
            m.won = won
            cambiadas.append(m)
    if cambiadas and not dry_run:
        Match.objects.bulk_update(cambiadas, ["won"])
    return len(cambiadas)


def _recompute_avisos(origenes: dict[int, list[dict]], dry_run: bool) -> int:
    """Rehace los avisos de quien gano, en el lugar en que estaban los viejos."""
    cambiadas = []
    for m in Match.objects.only("id", "warnings").iterator(chunk_size=500):
        if m.pk not in origenes:
            continue
        viejos = m.warnings or []
        quedan = [a for a in viejos if SIN_MARCADOR not in a]
        lugar = next((i for i, a in enumerate(viejos) if SIN_MARCADOR in a), len(viejos))
        rondas = sorted(origenes[m.pk], key=lambda r: r["pk"])
        nuevos = [*quedan[:lugar], *avisos_de_ganador(rondas), *quedan[lugar:]]
        if nuevos != viejos:
            m.warnings = nuevos
            cambiadas.append(m)
    if cambiadas and not dry_run:
        Match.objects.bulk_update(cambiadas, ["warnings"])
    return len(cambiadas)


def recompute(*, window: float | None = None, dry_run: bool = False) -> RecomputeResult:
    """Rehace quien gano, bajas, trades, quien te venga, `clutch_vs`, `clutch_kills` y `one_vx`.

    Tambien saca los teamkills de `kills` y `headshots` y rehace `Match.won`.
    Con `dry_run` cuenta lo mismo y no escribe nada.
    """
    if window is None:
        window = trade_window()

    result = RecomputeResult()
    rondas = Round.objects.select_related("match").prefetch_related("players", "events")
    with transaction.atomic():
        # de una vez y antes de tocar nada: la ronda siguiente puede venir en otro lote
        arranques: Arranques = {
            (match_id, numero): (antes or [], teams or [])
            for match_id, numero, antes, teams in Round.objects.values_list(
                "match_id", "number", "score_before", "teams"
            )
        }
        origenes: dict[int, list[dict]] = {}
        for rnd in rondas.iterator(chunk_size=200):
            jugadores = list(rnd.players.all())
            eventos = sorted(rnd.events.all(), key=lambda e: e.order)
            winner, origen = _origen_rehecho(rnd, jugadores, eventos, arranques)
            if origen:
                origenes.setdefault(rnd.match_id, []).append(
                    {"pk": rnd.pk, "roundNumber": rnd.number, "winnerSource": origen}
                )
                if _rehacer_resultado(rnd, winner, jugadores):
                    result.winners_changed += 1
                    if not dry_run:
                        rnd.save(update_fields=CAMPOS_RONDA)
            result.without_winner += rnd.my_team_won is None

            filas, trades = _recompute_round(
                rnd, jugadores, eventos, window, dry_run, rehecha=bool(origen)
            )
            result.rounds += 1
            result.players_changed += filas
            result.events_changed += trades
        result.matches_changed = _recompute_resultados(dry_run)
        result.warnings_changed = _recompute_avisos(origenes, dry_run)
    return result
