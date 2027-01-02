"""Metricas derivadas de una ronda parseada.

Toma el dict que devuelve `pydissect.round_to_dict` y calcula todo lo que el
formato .rec no entrega masticado: duelos de apertura, trades, muertes sin
trade, momento de la muerte, KST y la condicion de victoria.

Definiciones (documentadas a proposito, para que los numeros se puedan auditar)
-------------------------------------------------------------------------------
kills          bajas a rivales; los teamkills no cuentan
opening_kill   la primera baja de la ronda la hizo este jugador
opening_death  este jugador fue la primera baja de la ronda
opening_kill_traded  su apertura quedo tradeada: el equipo de la victima lo mato en la ventana
entry_kill     la primera baja de su equipo la hizo este jugador
trade_kills    mato al asesino de un compañero dentro de la ventana de trade
was_traded     un compañero vengo su muerte dentro de la ventana de trade
untraded_death murio y nadie lo vengo (la muerte mas caras del juego)
death_elapsed  segundos jugados de la fase de accion hasta su muerte
kst            aporto en la ronda: mato, sobrevivio o su muerte fue tradeada
clutch_vs      rivales vivos cuando quedo como unico vivo de su equipo (0 si nunca)
clutch_kills   bajas a rivales desde que quedo como unico vivo de su equipo (0 si nunca)
avenged_me     en la fila de un companero: vengo tu muerte (fue el trade de `was_traded`)
alive_not_avenged_me  en la fila de un companero: estaba vivo cuando caiste y no te vengo
one_vx         1vX de r6-dissect, pero quien se fue (PlayerLeave) esta fuera de la ronda
"""

from __future__ import annotations

from collections.abc import Iterable

from django.conf import settings

#: Default si Django no esta configurado (los tests del parser corren sueltos).
TRADE_WINDOW = 3.0

KILL = "Kill"
DEATH = "Death"
PLAYER_LEAVE = "PlayerLeave"
ATTACK = "Attack"
DEFENSE = "Defense"

BOMB_MODE = "Bomb"


def _clock_start(round_data: dict, events: list[dict]) -> float:
    start = float(round_data.get("clockStart") or 0)
    if start:
        return start
    # fallback: el reloj mas alto que aparezca en los eventos
    return max((e["clock"] for e in events), default=0.0)


def trade_window() -> float:
    """Ventana de trade configurada. Vive en settings para poder cambiarla."""
    return float(getattr(settings, "TRADE_WINDOW_SECONDS", TRADE_WINDOW) or TRADE_WINDOW)


def annotate_trades(kill_events: list[dict], team_of: dict, metrics: dict, window: float) -> None:
    """Marca trades sobre eventos y jugadores ya normalizados.

    Unica implementacion de la regla: la usan el import (`analyse_round`) y el
    recalculo (`manage.py recompute`). Si estuviera duplicada, cambiar la
    ventana daria numeros distintos segun por donde pasaste.

    Resetea antes de contar: al achicar la ventana hay que poder **sacar**
    trades que antes valian.
    """
    for m in metrics.values():
        m["was_traded"] = False
        m["trade_kills"] = 0
        m["opening_kill_traded"] = False
    for e in kill_events:
        e["traded"] = False
        e["traded_by"] = ""

    # una baja que venga a dos companeros es una sola baja: se cuenta por indice
    vengadoras: set[int] = set()
    for i, e in enumerate(kill_events):
        killer, victim = e["actor"], e["target"]
        victim_team = team_of.get(victim)
        if victim_team is None:
            continue
        for j in range(i + 1, len(kill_events)):
            later = kill_events[j]
            gap = e["clock"] - later["clock"]  # el reloj baja: gap >= 0 es "despues"
            if gap < 0 or gap > window:
                if gap > window:
                    break
                continue
            if later["target"] != killer:
                continue
            if team_of.get(later["actor"]) != victim_team:
                continue
            e["traded"] = True
            # `quien_te_venga` necesita saber cual companero vengo, no solo que hubo trade
            e["traded_by"] = later["actor"]
            if victim in metrics:
                metrics[victim]["was_traded"] = True
            vengadoras.add(j)
            break
    for j in vengadoras:
        actor = kill_events[j]["actor"]
        if actor in metrics:
            metrics[actor]["trade_kills"] += 1

    # `opening_kill` solo existe si la primera muerte de la ronda es un Kill, y
    # entonces ese Kill es `kill_events[0]`: la apertura devuelta es su marca
    # `traded`, la misma que muestra el timeline (ficha 76).
    if kill_events and kill_events[0]["traded"]:
        autor = metrics.get(kill_events[0]["actor"])
        if autor is not None and autor.get("opening_kill"):
            autor["opening_kill_traded"] = True

    for m in metrics.values():
        m["untraded_death"] = bool(m.get("died")) and not m["was_traded"]
        m["kst"] = bool(m.get("kills") or m.get("survived") or m["was_traded"])


def quien_te_venga(eventos: list[dict], team_of: dict, yo: str | None) -> dict[str, str]:
    """Por companero vivo cuando caiste: si vengo tu muerte o la vio sin vengarla.

    Unica implementacion: import, `recompute` y la migracion 0007; su firma no
    cambia. Devuelve `{nick: "avenged" | "alive_not"}` solo con los companeros
    que suman; el resto no aparece.

    Tu muerte es el primer `Kill` del feed (orden de la lista: los llamadores
    ordenan por `order`) con victima `yo`, y solo cuenta si su autor es rival
    segun `team_of`. Un `Death` sin autor, un teamkill o un autor que no figura
    en la ronda no le suman a nadie: no hay asesino que vengar (a diferencia de
    `was_traded`, que vale con cualquier `Kill` tuyo tradeado). Vivo es el
    companero sin `Kill` como victima, `Death` ni `PlayerLeave` antes de tu
    muerte. El vengador es `traded_by` del `Kill`, el que dejo `annotate_trades`
    con la ventana: no se recalcula aca, asi la ventana vive en un solo lugar.
    """
    if yo is None or yo not in team_of:
        return {}
    equipo = team_of[yo]
    afuera: set[str] = set()
    for e in eventos:
        kind = e.get("kind")
        if kind == KILL and e.get("target") == yo:
            asesino = team_of.get(e.get("actor"))
            if asesino is None or asesino == equipo:
                return {}
            vengador = e.get("traded_by") or ""
            return {
                nick: "avenged" if nick == vengador else "alive_not"
                for nick, t in team_of.items()
                if t == equipo and nick != yo and nick not in afuera
            }
        if kind == KILL:
            afuera.add(e.get("target"))
        elif kind in (DEATH, PLAYER_LEAVE):
            afuera.add(e.get("actor"))
    return {}


def companeros_por_vengar(eventos: list[dict], team_of: dict, yo) -> list[str]:
    """Quien vengo a cada companero que un rival mato contigo en la ronda.

    El reverso de `quien_te_venga`. Una entrada por oportunidad, en el orden del
    feed: `"me"`, `"other"` o `"nobody"`. Es una oportunidad de tiempo, no de
    distancia: el `.rec` no trae posiciones.

    No aplica la ventana: lee `traded`, que ya la trae del import o del ultimo
    `recompute`; con la de Ajustes, este panel se moveria y *Muerte tradeada*
    no. El vengador es el primer companero que mata despues a ese rival, la
    regla de la migracion 0007. Las claves son las de `team_of` (nick o id).
    """
    if yo is None or yo not in team_of:
        return []
    equipo = team_of[yo]
    oportunidades = []
    for i, e in enumerate(eventos):
        kind = e.get("kind")
        if kind in (DEATH, PLAYER_LEAVE):
            if e.get("actor") == yo:
                break
            continue
        if kind != KILL:
            continue
        asesino, victima = e.get("actor"), e.get("target")
        if victima == yo:
            break
        if team_of.get(victima) != equipo or team_of.get(asesino) in (None, equipo):
            continue
        if not e.get("traded"):
            oportunidades.append("nobody")
            continue
        vengador = next(
            (
                v.get("actor") for v in eventos[i + 1:]
                if v.get("kind") == KILL and v.get("target") == asesino
                and team_of.get(v.get("actor")) == equipo
            ),
            None,
        )
        oportunidades.append("me" if vengador == yo else "other")
    return oportunidades


def bajas_a_rivales(eventos: list[dict], team_of: dict[str, int]) -> dict[str, dict]:
    """Bajas y headshots de cada jugador contando solo rivales.

    Unica implementacion: la usan el import y `recompute`. El parser sigue a
    r6-dissect y suma todo `Kill` del autor; que un teamkill no sea una baja lo
    decide la app (decision del humano, ficha 67).

    Una victima que no figura en `team_of` cuenta: no hay como saber que es un
    compañero. Un suicidio registrado como `Kill` cae solo: es del mismo equipo.
    """
    valor = {nick: {"kills": 0, "headshots": 0} for nick in team_of}
    for e in eventos:
        if e.get("kind") != KILL:
            continue
        autor = e.get("actor")
        if autor not in team_of or team_of.get(e.get("target")) == team_of[autor]:
            continue
        valor[autor]["kills"] += 1
        if e.get("headshot"):
            valor[autor]["headshots"] += 1
    return valor


def _quedar_solo(
    eventos: list[dict], team_of: dict[str, int]
) -> tuple[dict[str, int], dict[str, int]]:
    """Rivales vivos y posicion en el feed del instante en que cada jugador quedo solo.

    `desde[nick]` es el indice del evento cuya muerte lo dejo solo, o -1 si su
    equipo arranco la ronda con uno solo. Solo aparece quien quedo solo con
    algun rival vivo. Es el algoritmo de `clutch_vs`; `clutch_kills` necesita
    ademas el instante, y separarlo garantiza que los dos miden lo mismo.
    """
    vivos = set(team_of)
    valor = dict.fromkeys(team_of, 0)
    desde: dict[str, int] = {}

    def marcar_solos(i: int) -> None:
        por_equipo: dict[int, list[str]] = {}
        for nick in vivos:
            por_equipo.setdefault(team_of[nick], []).append(nick)
        for nicks in por_equipo.values():
            if len(nicks) != 1 or valor[nicks[0]]:
                continue
            rivales = len(vivos) - 1
            if rivales:
                valor[nicks[0]] = rivales
                desde[nicks[0]] = i

    # un equipo puede arrancar con uno solo (abandonos de rondas previas,
    # custom): ese 1vX empieza antes de la primera baja
    marcar_solos(-1)
    for i, e in enumerate(eventos):
        kind = e.get("kind")
        if kind == KILL:
            muerto = e.get("target")
        elif kind in (DEATH, PLAYER_LEAVE):
            muerto = e.get("actor")
        else:
            continue
        if muerto not in vivos:
            continue
        vivos.discard(muerto)
        marcar_solos(i)
    return valor, desde


def estado_al_morir(eventos: list[dict], team_of: dict) -> dict:
    """Vivos de su equipo y rivales, contandose, justo antes de la muerte de cada jugador.

    Se anota la primera muerte del feed de cada uno (`Kill` sobre el o
    `Death` suyo), la misma eleccion que `analyse_round`. Un `PlayerLeave`
    resta un vivo pero no es una muerte: quien se fue no aparece, ni aunque
    el feed lo mate despues. Las claves son las de `team_of` (nick o id).
    """
    vivos = set(team_of)
    estado: dict = {}
    for e in eventos:
        kind = e.get("kind")
        if kind == KILL:
            muerto = e.get("target")
        elif kind in (DEATH, PLAYER_LEAVE):
            muerto = e.get("actor")
        else:
            continue
        if muerto not in vivos:
            continue
        if kind != PLAYER_LEAVE:
            equipo = team_of[muerto]
            aliados = sum(1 for j in vivos if team_of[j] == equipo)
            estado[muerto] = (aliados, len(vivos) - aliados)
        vivos.discard(muerto)
    return estado


def estado_al_matar(eventos: list[dict], team_of: dict) -> dict:
    """Vivos del equipo de quien mata (contandose) y rivales justo antes de cada baja suya.

    El reverso de `estado_al_morir`, con su mismo recorrido: cada baja ve el
    estado que dejo la anterior, sin agrupar por segundo. Un teamkill no es
    baja (como `kills` desde la ficha 67) y un `PlayerLeave` no es baja, pero
    los dos restan su vivo. Un `Kill` sin actor no se anota, y el de un actor
    que ya no esta vivo lo cuenta `bajas_despues_de_caer`; el muerto igual sale. Como los
    vivos solo bajan, un jugador no repite estado en la misma ronda.
    """
    vivos = set(team_of)
    bajas: dict = {}
    for e in eventos:
        kind = e.get("kind")
        if kind == KILL:
            muerto = e.get("target")
        elif kind in (DEATH, PLAYER_LEAVE):
            muerto = e.get("actor")
        else:
            continue
        if muerto not in vivos:
            continue
        actor = e.get("actor")
        if kind == KILL and actor in vivos and team_of[actor] != team_of[muerto]:
            equipo = team_of[actor]
            aliados = sum(1 for j in vivos if team_of[j] == equipo)
            bajas.setdefault(actor, []).append((aliados, len(vivos) - aliados))
        vivos.discard(muerto)
    return bajas


def bajas_despues_de_caer(eventos: list[dict], team_of: dict) -> dict:
    """Bajas a rivales que el feed atribuye a quien ya habia caido o se habia ido.

    Trampas y gadgets matan despues de que muere su dueno, y `kills` las cuenta
    (`clutch_kills` lo hace a proposito). `estado_al_matar` no les da estado:
    sin el autor vivo no hay "tus vivos" que contar. Tambien caen aca los trades
    del mismo tick que el feed ordena con tu muerte primero: sin agrupar por
    segundo no se pueden separar. Se devuelven aparte para que no se confundan
    con bajas que el feed no trae. Mismo recorrido.
    """
    vivos = set(team_of)
    bajas: dict = {}
    for e in eventos:
        kind = e.get("kind")
        if kind == KILL:
            muerto = e.get("target")
        elif kind in (DEATH, PLAYER_LEAVE):
            muerto = e.get("actor")
        else:
            continue
        if muerto not in vivos:
            continue
        actor = e.get("actor")
        if (kind == KILL and actor in team_of and actor not in vivos
                and team_of[actor] != team_of[muerto]):
            bajas[actor] = bajas.get(actor, 0) + 1
        vivos.discard(muerto)
    return bajas


def recorrido_de_vivos(eventos: list[dict], team_of: dict, equipo: int) -> list[tuple[int, int]]:
    """Estados `(vivos de equipo, vivos rivales)` por los que paso la ronda, desde el arranque.

    Mismo recorrido que `estado_al_morir`, pero aca un `PlayerLeave` y un
    teamkill tambien restan: quien se fue no ayuda a convertir la ventaja.

    Las salidas con el mismo `clock` se miden juntas: un trade en el mismo
    segundo no dejo a nadie con uno mas. Sin reloj (0 o ausente) cada salida
    se mide sola, y tambien las del ultimo reloj del feed: al plantar el juego
    deja de emitir el reloj y todo el post-plant hereda el mismo valor
    (`pydissect/events.py`, `_track_clock`), asi que ahi el reloj igual no dice
    que fueran simultaneas. Con un equipo sin vivos ya no hay duelo: ese estado
    no va y el recorrido termina ahi (vacio si uno arranca sin jugadores).
    """
    reloj_final = next(
        (e.get("clock") for e in reversed(eventos)
         if e.get("clock") and e.get("kind") in (KILL, DEATH, PLAYER_LEAVE)),
        None,
    )
    vivos = set(team_of)
    estados: list[tuple[int, int]] = []

    def medir() -> bool:
        mios = sum(1 for j in vivos if team_of[j] == equipo)
        suyos = len(vivos) - mios
        if mios == 0 or suyos == 0:
            return False
        estados.append((mios, suyos))
        return True

    if not medir():
        return estados
    pendiente = False
    reloj_pendiente = None
    for e in eventos:
        kind = e.get("kind")
        if kind == KILL:
            muerto = e.get("target")
        elif kind in (DEATH, PLAYER_LEAVE):
            muerto = e.get("actor")
        else:
            continue
        if muerto not in vivos:
            continue
        reloj = e.get("clock") or None
        if reloj == reloj_final:
            reloj = None
        if pendiente and (reloj is None or reloj != reloj_pendiente):
            if not medir():
                return estados
        vivos.discard(muerto)
        pendiente = True
        reloj_pendiente = reloj
    if pendiente:
        medir()
    return estados


def ventaja_maxima(eventos: list[dict], team_of: dict, equipo: int) -> int | None:
    """Mayor diferencia de vivos de `equipo` contra el resto tras cada salida del feed.

    La diferencia de arranque (un 5v4 de entrada) no cuenta sola: se mide
    recien despues de la primera salida, asi la ventaja es algo que paso en la
    ronda. La que deja a un equipo sin vivos tampoco, si no toda eliminacion
    ganada seria "ventaja". `None` si no queda ningun estado que medir.
    """
    # el primero es siempre el arranque: sin el, el recorrido viene vacio
    tras_salidas = recorrido_de_vivos(eventos, team_of, equipo)[1:]
    return max((mios - suyos for mios, suyos in tras_salidas), default=None)


def clutch_vs(eventos: list[dict], team_of: dict[str, int]) -> dict[str, int]:
    """Rivales vivos cuando cada jugador quedo como unico vivo de su equipo.

    Unica implementacion: la usan el import, `recompute` y la migracion que
    llena lo ya importado. No mira quien gano: un intento perdido tambien
    cuenta, que es justo lo que `one_vx` no deja ver.

    A diferencia de `died`, aca `PlayerLeave` mata: alguien que se fue no esta
    vivo para ayudarte.

    La importan las migraciones 0003 y 0005: su firma no cambia.
    """
    return _quedar_solo(eventos, team_of)[0]


def clutch_kills(eventos: list[dict], team_of: dict[str, int]) -> dict[str, int]:
    """Bajas a rivales de cada jugador desde que quedo como unico vivo de su equipo.

    Unica implementacion: la usan el import, `recompute` y la migracion que
    llena lo ya importado. Cuenta los eventos estrictamente posteriores al que
    lo dejo solo (el mismo instante de `clutch_vs`), o todo el feed si su
    equipo arranco con uno solo. La baja es la de `bajas_a_rivales`: sin
    teamkills ni suicidios, y una que el feed atribuye despues de morir
    (gadget) cuenta. Un clutch ganado con 0 es un clutch silencioso.

    Devuelve una clave por cada nick de `team_of`, como `clutch_vs`:
    `recompute` compara todos los campos de todos los jugadores.
    """
    _, desde = _quedar_solo(eventos, team_of)
    valor = dict.fromkeys(team_of, 0)
    for nick, i in desde.items():
        valor[nick] = bajas_a_rivales(eventos[i + 1:], team_of)[nick]["kills"]
    return valor


def equipo_ganador(teams: list[dict]) -> int | None:
    """Indice del equipo que gano la ronda, `None` si no hay ganador conocido.

    Si dos figuran con `won` gana el ultimo, como en r6-dissect. Lo usan el
    import y `recompute` para leer el ganador igual.
    """
    ganador = None
    for i, t in enumerate(teams or []):
        if t.get("won"):
            ganador = i
    return ganador


def one_vx(eventos: list[dict], team_of: dict[str, int], ganador: int | None) -> dict[str, int]:
    """1vX del ultimo en pie del equipo ganador.

    Unica implementacion: la usan el import y `recompute`. Sigue a
    `pydissect.stats.player_round_stats` (r6-dissect) con dos diferencias,
    decididas por el humano:

    - Quien se fue de la partida (`PlayerLeave`), compañero o rival, esta fuera
      de la ronda, como en `clutch_vs` (ficha 69). r6-dissect solo mira `died`,
      que un abandono no marca, y el que se fue seguia "vivo": te quitaba el
      clutch o sumaba al X.
    - Un teamkill no es una baja (ficha 67) y no suma al X, con la regla de
      `bajas_a_rivales`. r6-dissect lo suma: matar a tu ultimo compañero con
      los rivales ya muertos daba un 1v1 que nunca existio.

    Sin abandonos ni teamkills da exactamente lo de r6-dissect, incluida una
    rareza: una baja repetida descuenta dos veces. Sin ganador conocido nadie
    tiene 1vX (r6-dissect se lo da al equipo 0): un clutch es una ronda ganada.
    """
    valor = dict.fromkeys(team_of, 0)
    if ganador is None:
        return valor
    equipo = ganador

    # primer recorrido: quien sale y cuando; los eventos que no cuentan
    # (sobre alguien que ya se fue, o el abandono de un muerto) quedan fuera
    salida: dict[str, int] = {}
    se_fue: set[str] = set()
    cuentan: list[tuple[int, str]] = []
    ultima_muerte: tuple[int, str] | None = None
    for i, e in enumerate(eventos):
        kind = e.get("kind")
        if kind == KILL:
            nick = e.get("target")
        elif kind in (DEATH, PLAYER_LEAVE):
            nick = e.get("actor")
        else:
            continue
        if nick not in team_of or nick in se_fue:
            continue
        if kind == PLAYER_LEAVE:
            if nick in salida:
                continue
            se_fue.add(nick)
        else:
            ultima_muerte = (i, nick)
        salida.setdefault(nick, i)
        cuentan.append((i, nick))

    ganadores = [nick for nick, t in team_of.items() if t == equipo]
    en_pie = [nick for nick in ganadores if nick not in salida]
    ultimo = None
    if len(en_pie) == 1:
        ultimo = en_pie[0]
    elif not en_pie and ultima_muerte is not None:
        i, nick = ultima_muerte
        # sin abandonos siempre se cumple; con ellos evita darle el clutch a
        # quien murio con un compañero en la ronda que se fue despues
        if team_of[nick] == equipo and all(salida[n] < i for n in ganadores if n != nick):
            ultimo = nick
    if ultimo is None:
        return valor

    descuentos = {i for i, nick in cuentan if team_of[nick] == equipo}
    quedan = len(ganadores)
    x = 0
    for i, e in enumerate(eventos):
        if i in descuentos:
            quedan -= 1
        if (e.get("kind") == KILL and e.get("actor") == ultimo and quedan < 2
                and team_of.get(e.get("target")) != equipo):
            x += 1
    x += sum(1 for nick, t in team_of.items() if t != equipo and nick not in salida)
    valor[ultimo] = x
    return valor


def cierre(
    winner: int | None, jugadores: Iterable[tuple[int, bool]], clock_end: float, is_bomb: bool
) -> tuple[str, bool, bool]:
    """Condicion de victoria, si es certera, y si hubo un posible plant.

    `jugadores` son pares (equipo, murio). Unica implementacion: la usan el
    import y `recompute`. Sin ganador no hay condicion ni plant que inferir.
    """
    if winner is None:
        return "", False, False
    del_perdedor = [murio for equipo, murio in jugadores if equipo == winner ^ 1]
    if del_perdedor and all(del_perdedor):
        return "KilledOpponents", True, False
    # sin datos del defuser en las temporadas nuevas no podemos separar
    # plant/defuse de tiempo agotado; se marca como no certero.
    return "ObjectiveOrTime", False, bool(is_bomb and clock_end > 5)


def analyse_round(round_data: dict, window: float | None = None) -> dict:
    """Devuelve eventos anotados + metricas por jugador para una ronda."""
    players = round_data.get("players", [])
    teams = round_data.get("teams", [{}, {}])
    team_of = {p["username"]: p.get("teamIndex", 0) for p in players}

    roles = {i: (t.get("role") or "") for i, t in enumerate(teams)}
    if not roles.get(0) and not roles.get(1):
        roles = {0: "", 1: ""}

    # ---------------------------------------------------------------- eventos
    events: list[dict] = []
    for i, u in enumerate(round_data.get("matchFeedback", [])):
        kind = u["type"]["name"] if isinstance(u.get("type"), dict) else str(u.get("type"))
        events.append(
            {
                "order": i,
                "kind": kind,
                "clock": float(u.get("timeInSeconds") or 0),
                "clock_raw": u.get("time") or "",
                "actor": u.get("username") or "",
                "target": u.get("target") or "",
                "headshot": u.get("headshot"),
                "operator": (u.get("operator") or {}).get("name", "") if u.get("operator") else "",
                "message": u.get("message") or "",
                "traded": False,
            }
        )

    clock_start = _clock_start(round_data, events)
    for e in events:
        e["elapsed"] = round(max(clock_start - e["clock"], 0.0), 2) if e["clock"] else 0.0

    kill_events = [e for e in events if e["kind"] == KILL]
    death_events = [e for e in events if e["kind"] in (KILL, DEATH)]

    # ---------------------------------------------------------------- base
    stats = {}
    for s in round_data.get("stats", []):
        stats[s["username"]] = s

    metrics: dict[str, dict] = {}
    for p in players:
        name = p["username"]
        s = stats.get(name, {})
        team = p.get("teamIndex", 0)
        metrics[name] = {
            "username": name,
            "team_index": team,
            "side": roles.get(team, ""),
            "operator": (p.get("operator") or {}).get("name", ""),
            "operator_id": (p.get("operator") or {}).get("id", 0),
            "spawn": p.get("spawn", ""),
            "profile_id": p.get("profileID", ""),
            "kills": int(s.get("kills", 0)),
            "died": bool(s.get("died", False)),
            "headshots": int(s.get("headshots", 0)),
            "assists": int(s.get("assists", 0)),
            "score": int(s.get("score", 0)),
            "one_vx": int(s.get("1vX", 0)),
            "clutch_vs": 0,
            "clutch_kills": 0,
            "opening_kill": False,
            "opening_death": False,
            "opening_kill_traded": False,
            "entry_kill": False,
            "trade_kills": 0,
            "was_traded": False,
            "untraded_death": False,
            "death_clock": None,
            "death_elapsed": None,
            "survived": not bool(s.get("died", False)),
            "kst": False,
        }

    # ---------------------------------------------------------------- aperturas
    if death_events:
        first = death_events[0]
        if first["kind"] == KILL:
            if first["actor"] in metrics:
                metrics[first["actor"]]["opening_kill"] = True
            if first["target"] in metrics:
                metrics[first["target"]]["opening_death"] = True
        elif first["actor"] in metrics:
            metrics[first["actor"]]["opening_death"] = True

    seen_team_kill: set[int] = set()
    for e in kill_events:
        team = team_of.get(e["actor"])
        if team is None or team in seen_team_kill:
            continue
        seen_team_kill.add(team)
        if e["actor"] in metrics:
            metrics[e["actor"]]["entry_kill"] = True

    # ---------------------------------------------------------------- muertes
    for e in death_events:
        victim = e["target"] if e["kind"] == KILL else e["actor"]
        m = metrics.get(victim)
        if not m:
            continue
        # se guarda la primera muerte registrada del jugador
        if m["death_clock"] is None:
            m["death_clock"] = e["clock"]
            m["death_elapsed"] = e["elapsed"]
        m["died"] = True
        m["survived"] = False

    for nick, vs in clutch_vs(events, team_of).items():
        if nick in metrics:
            metrics[nick]["clutch_vs"] = vs
    for nick, k in clutch_kills(events, team_of).items():
        if nick in metrics:
            metrics[nick]["clutch_kills"] = k

    # antes de los trades: `kst` sale de `kills`
    for nick, bajas in bajas_a_rivales(events, team_of).items():
        if nick in metrics:
            metrics[nick].update(bajas)

    # ---------------------------------------------------------------- trades
    annotate_trades(kill_events, team_of, metrics, trade_window() if window is None else window)

    # ---------------------------------------------------------------- resultado
    winner = equipo_ganador(teams)
    team_sizes: dict[int, int] = {}
    team_deaths: dict[int, int] = {}
    for m in metrics.values():
        t = m["team_index"]
        team_sizes[t] = team_sizes.get(t, 0) + 1
        if m["died"]:
            team_deaths[t] = team_deaths.get(t, 0) + 1

    clock_end = float(round_data.get("clockEnd") or 0)
    win_condition, certain, possible_plant = cierre(
        winner,
        [(m["team_index"], m["died"]) for m in metrics.values()],
        clock_end,
        (round_data.get("gamemode") or {}).get("name") == BOMB_MODE,
    )

    for m in metrics.values():
        m["won"] = winner is not None and m["team_index"] == winner

    for nick, vx in one_vx(events, team_of, winner).items():
        if nick in metrics:
            metrics[nick]["one_vx"] = vx

    return {
        "events": events,
        "players": metrics,
        "winner": winner,
        "win_condition": win_condition,
        "win_condition_certain": certain,
        "possible_plant": possible_plant,
        "clock_start": clock_start,
        "clock_end": clock_end,
        "team_sizes": team_sizes,
        "team_deaths": team_deaths,
    }
