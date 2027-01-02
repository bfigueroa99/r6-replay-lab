"""Motor de insights: convierte los agregados en cosas concretas que corregir.

Reglas explicitas, con muestra minima en cada una para no sacar conclusiones de
tres rondas. Cada insight trae el numero, la referencia con la que se compara y
que hacer al respecto.
"""

from __future__ import annotations

from . import aggregates as agg

SEVERITY_ORDER = {"alta": 0, "media": 1, "baja": 2, "positivo": 3}

#: Del lado como lo nombra la senal al valor que acepta el filtro `side`.
LADO = {"ataque": "Attack", "defensa": "Defense"}


def _insight(
    key: str,
    severity: str,
    title: str,
    detail: str,
    action: str,
    *,
    metric: str = "",
    value=None,
    baseline=None,
    sample: int = 0,
    scope: str = "general",
    filters: dict | None = None,
    target: str = "/",
) -> dict:
    # `filters` son los que definen la senal, en los nombres de la API: la UI
    # los suma a los de la barra para abrir `target` con esas rondas
    return {
        "key": key,
        "severity": severity,
        "title": title,
        "detail": detail,
        "action": action,
        "metric": metric,
        "value": value,
        "baseline": baseline,
        "sample": sample,
        "scope": scope,
        "filters": filters or {},
        "target": target,
    }


def _winrate_junto(filas: list[dict]) -> float | None:
    """Rondas ganadas de varias filas juntas; `None` sin ninguna con ganador.

    Nunca 0 por falta de datos: un 0 % inventado dispararia la senal solo.
    """
    decididas = sum(f["rounds_decided"] for f in filas)
    return sum(f["rounds_won"] for f in filas) / decididas * 100 if decididas else None


def build_insights(**filters) -> dict:
    """Devuelve los insights ordenados por severidad."""
    over = agg.overview(**filters)
    overall = over["overall"]
    attack = over["attack"]
    defense = over["defense"]
    insights: list[dict] = []

    if (overall.get("rounds") or 0) < 20:
        return {
            "insights": [
                _insight(
                    "sin-datos",
                    "baja",
                    "Falta volumen para sacar conclusiones",
                    f"Tienes {overall.get('rounds') or 0} rondas importadas. "
                    "Con menos de 20 cualquier porcentaje es ruido.",
                    "Juega e importa unas cuantas partidas más y vuelve a mirar esto.",
                    metric="rounds",
                    value=overall.get("rounds") or 0,
                    baseline=20,
                    sample=overall.get("rounds") or 0,
                )
            ],
            "totals": overall,
        }

    insights += _opening_duels(overall, attack, defense)
    insights += _trades(overall)
    insights += _early_deaths(attack, defense)
    insights += _sides(attack, defense)
    insights += _aim(overall)
    insights += _impact(overall)
    insights += _maps(overall, **filters)
    insights += _sites(overall, **filters)
    insights += _operators(overall, **filters)
    insights += _spawns(overall, **filters)
    insights += _posicion(**filters)
    insights += _round_flow(**filters)
    insights += _sesiones(**filters)
    insights += _momento_de_la_muerte(**filters)
    insights += _duelos_por_operador(**filters)
    insights += _nemesis(**filters)
    insights += _form(overall, **filters)

    if filters.get("map"):
        # la senal ya salio dentro del mapa de la barra; su slug pisaria una
        # version elegida (`map_id`) y el enlace abriria las dos versiones
        for insight in insights:
            insight["filters"].pop("map", None)
    insights.sort(key=lambda i: (SEVERITY_ORDER.get(i["severity"], 9), -(i["sample"] or 0)))
    return {"insights": insights, "totals": overall}


# --------------------------------------------------------------------- reglas


def _opening_duels(overall, attack, defense) -> list[dict]:
    out = []
    duels = overall.get("opening_duels") or 0
    wr = overall.get("opening_winrate")
    tras_ganarla = overall.get("winrate_after_opening_kill")
    tras_perderla = overall.get("winrate_after_opening_death")
    que_pasa_despues = ""
    if tras_ganarla is not None and tras_perderla is not None:
        que_pasa_despues = (
            f" Cuando ganas la apertura la ronda se te va en {tras_ganarla:.0f}% de victorias; "
            f"cuando la pierdes, {tras_perderla:.0f}%."
        )
    if duels >= 20 and wr is not None:
        if wr < 45:
            out.append(
                _insight(
                    "duelos-apertura",
                    "alta" if wr < 38 else "media",
                    f"Pierdes el {100 - wr:.0f}% de los duelos de apertura",
                    f"Ganaste {overall['opening_kills']} de {duels} primeros duelos."
                    f"{que_pasa_despues}",
                    "Deja de tomar el primer duelo sin apoyo: pide que alguien te siga a "
                    "distancia de trade, o cede el primer contacto y juega el refrag.",
                    metric="opening_winrate",
                    value=wr,
                    baseline=50,
                    sample=duels,
                )
            )
        elif wr >= 58:
            out.append(
                _insight(
                    "duelos-apertura-fuerte",
                    "positivo",
                    f"Ganas el {wr:.0f}% de los duelos de apertura",
                    f"{overall['opening_kills']} de {duels}. Es tu mejor herramienta.",
                    "Pide explícitamente el rol de entry/primer contacto y que te sigan "
                    "para tradear.",
                    metric="opening_winrate",
                    value=wr,
                    baseline=50,
                    sample=duels,
                )
            )

    for label, row in (("ataque", attack), ("defensa", defense)):
        d = row.get("opening_duels") or 0
        w = row.get("opening_winrate")
        if d >= 15 and w is not None and w < 40:
            out.append(
                _insight(
                    f"duelos-apertura-{label}",
                    "media",
                    f"En {label} los primeros duelos se te van ({w:.0f}%)",
                    f"{row['opening_kills']} de {d} duelos ganados en {label}.",
                    (
                        "En ataque: usa dron antes de cruzar y no pelees a la salida del spawn."
                        if label == "ataque"
                        else "En defensa: no hagas roam agresivo los primeros 20 segundos, "
                        "consolida y usa cámara."
                    ),
                    metric="opening_winrate",
                    value=w,
                    baseline=50,
                    sample=d,
                    scope=label,
                    filters={"side": LADO[label]},
                )
            )
    return out


def _trades(overall) -> list[dict]:
    deaths = overall.get("deaths") or 0
    untraded = overall.get("untraded_death_pct")
    if deaths >= 30 and untraded is not None and untraded > 65:
        return [
            _insight(
                "muertes-sin-trade",
                "alta" if untraded > 78 else "media",
                f"El {untraded:.0f}% de tus muertes no las venga nadie",
                f"{overall['untraded_deaths']} de {deaths} muertes quedaron sin trade. "
                "Eso significa que te mueres lejos del equipo o primero de todos.",
                "Juega a menos de 5 segundos de un compañero: si te matan, el que te sigue "
                "tiene que poder ver al asesino sin rotar medio mapa.",
                metric="untraded_death_pct",
                value=untraded,
                baseline=60,
                sample=deaths,
            )
        ]
    if deaths >= 30 and untraded is not None and untraded < 45:
        return [
            _insight(
                "muertes-tradeadas",
                "positivo",
                f"Solo el {untraded:.0f}% de tus muertes queda sin vengar",
                "Estás jugando pegado al equipo; tus muertes cuestan poco.",
                "Mantén esa distancia y aprovéchala para forzar duelos que te favorezcan.",
                metric="untraded_death_pct",
                value=untraded,
                baseline=60,
                sample=deaths,
            )
        ]
    return []


def _early_deaths(attack, defense) -> list[dict]:
    out = []
    for label, row, limit in (("ataque", attack, 50), ("defensa", defense, 45)):
        avg = row.get("avg_death_elapsed")
        deaths = row.get("deaths") or 0
        if deaths >= 20 and avg is not None and avg < limit:
            out.append(
                _insight(
                    f"muerte-temprana-{label}",
                    "media",
                    f"En {label} mueres a los {avg:.0f}s promedio",
                    f"Sobre {deaths} muertes. La ronda dura ~3 minutos: te estás quedando "
                    "fuera de la mayor parte de la ronda.",
                    (
                        "En ataque, gasta los primeros 40s en dronear y abrir paredes, no en "
                        "buscar pelea."
                        if label == "ataque"
                        else "En defensa, arma el sitio primero y sal a roamear después de que "
                        "sepas de dónde vienen."
                    ),
                    metric="avg_death_elapsed",
                    value=avg,
                    baseline=limit,
                    sample=deaths,
                    scope=label,
                    filters={"side": LADO[label]},
                )
            )
    return out


#: Con menos muertes de un lado, los porcentajes de la distribucion son ruido.
MUESTRA_MUERTES = 25


def _momento_de_la_muerte(**filters) -> list[dict]:
    """Los dos extremos de la distribucion: salir temprano y quedarse sin tiempo.

    Son problemas distintos con arreglos opuestos, y el promedio de
    `avg_death_elapsed` los tapa a los dos: quien muere mitad a los 20 y mitad a
    los 170 tiene el mismo promedio que quien muere siempre a los 95.
    """
    timing = agg.death_timing(**filters)
    out = []

    for clave, label in (("attack", "ataque"), ("defense", "defensa")):
        fila = timing[clave]
        if fila["deaths"] < MUESTRA_MUERTES:
            continue

        # un sexto de la ronda son los primeros 30s: mas de un cuarto de las
        # muertes ahi es concentracion, no reparto normal
        if (fila["first30_pct"] or 0) >= 25:
            out.append(
                _insight(
                    f"muertes-tempranas-{label}",
                    "media",
                    f"En {label} el {fila['first30_pct']:.0f}% de tus muertes es en los "
                    "primeros 30s",
                    f"{fila['first30']} de {fila['deaths']} muertes en {label} pasan antes de que "
                    "la ronda se arme. Mueres con información de nadie y con el equipo todavía "
                    "agrupado.",
                    (
                        "En ataque: dronea antes de cruzar y no pelees el spawnpeek."
                        if label == "ataque"
                        else "En defensa: no salgas a roamear en los primeros segundos; consolida "
                        "el sitio y sal cuando sepas de dónde vienen."
                    ),
                    metric="first30_pct",
                    value=fila["first30_pct"],
                    baseline=25,
                    sample=fila["deaths"],
                    scope=label,
                    filters={"side": LADO[label]},
                )
            )

    ataque = timing["attack"]
    if ataque["deaths"] >= MUESTRA_MUERTES and (ataque["last30_pct"] or 0) >= 25:
        out.append(
            _insight(
                "sin-tiempo-ataque",
                "media",
                f"En ataque mueres con el reloj casi agotado el "
                f"{ataque['last30_pct']:.0f}% de las veces",
                f"{ataque['last30']} de {ataque['deaths']} muertes en ataque pasan con menos de "
                f"{agg.CLOCK_TAIL} segundos de reloj. A esa altura la ronda ya no da para plantar: "
                "la ejecución nunca llegó a empezar.",
                "Ponle hora al ataque: dronea y abre los primeros 60 segundos, pero entra antes "
                "del minuto y medio aunque la información no esté completa. Llegar tarde al sitio "
                "es perder la ronda sin pelearla.",
                metric="last30_pct",
                value=ataque["last30_pct"],
                baseline=25,
                sample=ataque["deaths"],
                scope="ataque",
                filters={"side": "Attack"},
            )
        )
    return out


def _sides(attack, defense) -> list[dict]:
    a, d = attack.get("winrate"), defense.get("winrate")
    ar, dr = attack.get("rounds") or 0, defense.get("rounds") or 0
    if a is None or d is None or min(ar, dr) < 25:
        return []
    gap = a - d
    if abs(gap) < 12:
        return []
    weak, strong = ("ataque", "defensa") if gap < 0 else ("defensa", "ataque")
    weak_wr, strong_wr = (a, d) if gap < 0 else (d, a)
    return [
        _insight(
            "desbalance-lados",
            "media",
            f"Tu {weak} rinde {abs(gap):.0f} puntos menos que tu {strong}",
            f"{weak}: {weak_wr:.0f}% de rondas ganadas · {strong}: {strong_wr:.0f}%.",
            (
                "Dedica una sesión a revisar ejecuciones de ataque: sitios donde entras, "
                "quién abre, quién tradea."
                if weak == "ataque"
                else "Revisa tus setups de defensa: refuerzos, ángulos y dónde te paras "
                "en los sitios que más juegas."
            ),
            metric="winrate",
            value=weak_wr,
            baseline=strong_wr,
            sample=min(ar, dr),
            scope=weak,
            filters={"side": LADO[weak]},
        )
    ]


def _aim(overall) -> list[dict]:
    kills = overall.get("kills") or 0
    hs = overall.get("hs_pct")
    if kills < 40 or hs is None:
        return []
    if hs < 25:
        return [
            _insight(
                "headshots",
                "media",
                f"Solo {hs:.0f}% de tus bajas son headshot",
                f"{overall['headshots']} de {kills} bajas. En Siege la cabeza mata de un tiro: "
                "un hs% bajo suele ser crosshair placement, no puntería.",
                "Apunta a la altura de cabeza mientras te mueves y haz 10 minutos de "
                "campo de tiro antes de jugar ranked.",
                metric="hs_pct",
                value=hs,
                baseline=30,
                sample=kills,
            )
        ]
    if hs >= 45:
        return [
            _insight(
                "headshots-fuerte",
                "positivo",
                f"{hs:.0f}% de headshots",
                f"{overall['headshots']} de {kills} bajas. Tu mecánica no es el problema.",
                "Si el winrate no acompaña, el trabajo está en decisiones y posición, no en aim.",
                metric="hs_pct",
                value=hs,
                baseline=30,
                sample=kills,
            )
        ]
    return []


def _impact(overall) -> list[dict]:
    out = []
    rounds = overall.get("rounds") or 0
    kst = overall.get("kst_pct")
    if rounds >= 40 and kst is not None and kst < 65:
        out.append(
            _insight(
                "kst",
                "alta" if kst < 55 else "media",
                f"Aportas algo en solo el {kst:.0f}% de las rondas",
                f"KST = rondas donde matas, sobrevives o tu muerte se tradea. "
                f"{overall['kst_rounds']} de {rounds}. El resto son rondas en las que el "
                "equipo jugó con uno menos.",
                "Antes que buscar más kills, apunta a no morir gratis: sobrevivir ya cuenta.",
                metric="kst_pct",
                value=kst,
                baseline=70,
                sample=rounds,
            )
        )
    clutch = overall.get("clutch_rounds") or 0
    if rounds >= 40 and clutch == 0:
        out.append(
            _insight(
                "sin-clutches",
                "baja",
                "No tienes rondas 1vX ganadas",
                f"En {rounds} rondas no cerraste ninguna quedándote solo.",
                "Cuando quedes último, juega el reloj y separa los duelos: uno a la vez, "
                "nunca dos ángulos abiertos.",
                metric="clutch_rounds",
                value=0,
                baseline=1,
                sample=rounds,
            )
        )
    return out


def _rondas_del_winrate(*filas: dict) -> str:
    """De cuantas rondas sale el winrate de esas filas, para ponerlo junto al %.

    Una ronda sin ganador no entra al porcentaje: si hay alguna se aclara, porque
    la muestra de la senal (`sample`) sigue siendo todo lo jugado.
    """
    con_ganador = sum(f["rounds_decided"] for f in filas)
    todas = sum(f["rounds"] for f in filas)
    rondas = "1 ronda" if con_ganador == 1 else f"{con_ganador} rondas"
    return rondas + (" con ganador" if con_ganador < todas else "")


def _pct_o_raya(valor: float | None) -> str:
    return "—" if valor is None else f"{valor:.0f}%"


def _maps(overall, **filters) -> list[dict]:
    base = overall.get("winrate")
    if base is None:
        return []
    rows = [r for r in agg.by_map(min_rounds=15, **filters) if r.get("winrate") is not None]
    if len(rows) < 2:
        return []
    out = []
    worst = min(rows, key=lambda r: r["winrate"])
    if worst["winrate"] < base - 10:
        out.append(
            _insight(
                "mapa-debil",
                "media",
                f"{worst['map']} es tu peor mapa ({worst['winrate']:.0f}%)",
                f"{worst['rounds']} rondas jugadas, contra un {base:.0f}% general. "
                f"Ataque {_pct_o_raya(worst.get('attack_winrate'))} · "
                f"defensa {_pct_o_raya(worst.get('defense_winrate'))}.",
                f"Elige un solo sitio de {worst['map']} y apréndetelo completo: refuerzos, "
                "rotaciones y dos ángulos de defensa. Es más rentable que estudiar el mapa entero.",
                metric="winrate",
                value=worst["winrate"],
                baseline=base,
                sample=worst["rounds"],
                scope=worst["map"],
                filters={"map": worst["slug"]},
            )
        )
    best = max(rows, key=lambda r: r["winrate"])
    if best["winrate"] > base + 10:
        out.append(
            _insight(
                "mapa-fuerte",
                "positivo",
                f"{best['map']} es tu mapa ({best['winrate']:.0f}%)",
                f"{_rondas_del_winrate(best)}, {best['winrate'] - base:+.0f} puntos sobre tu "
                "promedio.",
                "Cuando puedas votar o banear, empuja para jugar este mapa.",
                metric="winrate",
                value=best["winrate"],
                baseline=base,
                sample=best["rounds"],
                scope=best["map"],
                filters={"map": best["slug"]},
            )
        )
    return out


def _sites(overall, **filters) -> list[dict]:
    base = overall.get("winrate")
    rows = [r for r in agg.by_site(min_rounds=8, **filters) if r.get("winrate") is not None]
    if base is None or not rows:
        return []
    worst = min(rows, key=lambda r: r["winrate"])
    if worst["winrate"] >= base - 15:
        return []
    return [
        _insight(
            "sitio-debil",
            "media",
            f"{worst['site']} en {worst['map']}: {worst['winrate']:.0f}% de rondas ganadas",
            f"{_rondas_del_winrate(worst)} en ese sitio, {base - worst['winrate']:.0f} puntos "
            "bajo tu promedio.",
            "Anota qué hacen distinto los equipos que te ganan ahí: por dónde entran y qué "
            "pared abren primero. Es el sitio con más retorno para estudiar.",
            metric="winrate",
            value=worst["winrate"],
            baseline=base,
            sample=worst["rounds"],
            scope=f"{worst['map']} · {worst['site']}",
            filters={"map": worst["slug"], "site": worst["site"]},
        )
    ]


def _operators(overall, **filters) -> list[dict]:
    base_wr = overall.get("winrate")
    base_kpr = overall.get("kpr")
    rows = [r for r in agg.by_operator(min_rounds=12, **filters) if r.get("winrate") is not None]
    if base_wr is None or not rows:
        return []
    out = []
    bad = [
        r
        for r in rows
        if r["winrate"] < base_wr - 12 or (base_kpr and (r.get("kpr") or 0) < base_kpr * 0.7)
    ]
    if bad:
        worst = min(bad, key=lambda r: r["winrate"])
        out.append(
            _insight(
                "operador-debil",
                "media",
                f"Con {worst['operator']} rindes por debajo de tu promedio",
                f"{_rondas_del_winrate(worst)} · {worst['winrate']:.0f}% ganadas · "
                f"{worst.get('kpr') or 0:.2f} kills por ronda (tu promedio: {base_kpr:.2f}).",
                f"O te dedicas a aprender {worst['operator']} de verdad (utilidad incluida) o "
                "lo saltas y te quedas con tu pool corto.",
                metric="winrate",
                value=worst["winrate"],
                baseline=base_wr,
                sample=worst["rounds"],
                scope=worst["operator"],
                filters={"operator": worst["operator"], "side": worst["side"]},
            )
        )
    good = [r for r in rows if r["winrate"] > base_wr + 10]
    if good:
        best = max(good, key=lambda r: r["winrate"])
        out.append(
            _insight(
                "operador-fuerte",
                "positivo",
                f"{best['operator']} es tu mejor operador ({best['winrate']:.0f}%)",
                f"{best['rounds']} rondas · {best.get('kpr') or 0:.2f} kills por ronda.",
                "Priorízalo en el pick y arma tu pool alrededor de ese rol.",
                metric="winrate",
                value=best["winrate"],
                baseline=base_wr,
                sample=best["rounds"],
                scope=best["operator"],
                filters={"operator": best["operator"], "side": best["side"]},
            )
        )
    return out


def _spawns(overall, **filters) -> list[dict]:
    rows = [r for r in agg.by_spawn(min_rounds=8, **filters) if r.get("winrate") is not None]
    base = overall.get("winrate")
    if base is None or len(rows) < 3:
        return []
    worst = min(rows, key=lambda r: r["winrate"])
    if worst["winrate"] >= base - 18:
        return []
    return [
        _insight(
            "spawn-debil",
            "baja",
            f"Atacando desde {worst['spawn']} ({worst['map']}) ganas {worst['winrate']:.0f}%",
            f"{_rondas_del_winrate(worst)} desde ese spawn.",
            "Cambia la ruta de entrada desde ese spawn: si siempre vas por el mismo lado, "
            "la defensa ya lo tiene resuelto.",
            metric="winrate",
            value=worst["winrate"],
            baseline=base,
            sample=worst["rounds"],
            scope=f"{worst['map']} · {worst['spawn']}",
            # no hay filtro de spawn: el corte mas fino que la barra tiene es mapa y ataque
            filters={"map": worst["slug"], "side": "Attack"},
        )
    ]


#: Muestra minima de una zona para la senal del Coach, igual que sitio y spawn.
POSICION_MIN_RONDAS_COACH = 8


def _posicion(**filters) -> list[dict]:
    """Solo redacta el veredicto que ya trae `positioning`: la regla vive alla."""
    datos = agg.positioning(min_rounds=POSICION_MIN_RONDAS_COACH, **filters)
    zonas = []
    for fila in datos["sites"]:
        zonas.append((fila, f"{fila['site']} ({fila['map']})",
                      f"{fila['map']} · {fila['site']}", "resto de tu historial",
                      {"map": fila["slug"], "site": fila["site"]}))
    for fila in datos["spawns"]:
        zonas.append((fila, f"el spawn {fila['spawn']} ({fila['map']})",
                      f"{fila['map']} · {fila['spawn']} (ataque)", "resto de tu ataque",
                      {"map": fila["slug"], "side": "Attack"}))
    out = []
    dormideros = [z for z in zonas if z[0]["verdict"] == "dormidero"]
    if dormideros:
        fila, zona, alcance, resto, filtros = max(
            dormideros, key=lambda z: z[0]["caught_out_delta"]
        )
        out.append(
            _insight(
                "zona-dormidero",
                "media",
                f"En {zona} te agarran fuera de posición el "
                f"{fila['caught_out_pct']:.0f}% de las rondas",
                f"{fila['rounds']} rondas ahí, {fila['caught_out_delta']:+.0f} puntos contra el "
                f"{fila['rest_caught_out_pct']:.0f}% del {resto} "
                f"(margen ±{fila['margin']:.0f}).",
                "Cambia dónde tomas el primer duelo en esa zona y juega más cerca de un "
                "compañero: morir sin aportar y sin que nadie te vengue es la muerte más cara.",
                metric="caught_out_pct",
                value=fila["caught_out_pct"],
                baseline=fila["rest_caught_out_pct"],
                sample=fila["rounds"],
                scope=alcance,
                filters=filtros,
            )
        )
    solidas = [z for z in zonas if z[0]["verdict"] == "solido"]
    if solidas:
        fila, zona, alcance, resto, filtros = min(
            solidas, key=lambda z: z[0]["caught_out_delta"]
        )
        out.append(
            _insight(
                "zona-solida",
                "positivo",
                f"En {zona} te sostienes",
                f"{fila['rounds']} rondas con {fila['caught_out_pct']:.0f}% fuera de posición, "
                f"{abs(fila['caught_out_delta']):.0f} puntos bajo el {resto}.",
                "Fíjate qué haces distinto ahí (desde dónde miras, con quién juegas) y "
                "llévatelo a las zonas que te cuestan.",
                metric="caught_out_pct",
                value=fila["caught_out_pct"],
                baseline=fila["rest_caught_out_pct"],
                sample=fila["rounds"],
                scope=alcance,
                filters=filtros,
            )
        )
    return out


def _round_flow(**filters) -> list[dict]:
    rows = [r for r in agg.by_round_number(**filters) if (r.get("rounds") or 0) >= 8]
    if len(rows) < 4:
        return []
    early = [r for r in rows if r["round_number"] < 3]
    late = [r for r in rows if r["round_number"] >= 6]
    if not early or not late:
        return []
    al_inicio, al_final = _winrate_junto(early), _winrate_junto(late)
    sample = sum(r["rounds"] for r in late)
    if al_inicio is None or al_final is None or al_inicio - al_final < 15:
        return []
    return [
        _insight(
            "rondas-finales",
            "media",
            f"Te caes en las rondas finales ({al_final:.0f}% vs {al_inicio:.0f}% al principio)",
            f"Primeras 3 rondas: {al_inicio:.0f}% ganadas. Ronda 7 en adelante: "
            f"{al_final:.0f}% ({_rondas_del_winrate(*late)}).",
            "Cuando el marcador está apretado, simplifica: menos jugadas nuevas, más "
            "ejecución del setup que ya te funcionó en la primera mitad.",
            metric="winrate",
            value=round(al_final, 1),
            baseline=round(al_inicio, 1),
            sample=sample,
        )
    ]


#: Desde que partida de la sesion se considera "tarde". Es la pregunta natural
#: ("me quedo una mas?"), y fijarla evita salir a buscar el corte que mas
#: conviene entre varios, que es una forma barata de encontrar patrones falsos.
CORTE_SESION = 3


def _sesiones(**filters) -> list[dict]:
    """Compara el arranque de la sesion contra la parte tardia."""
    rows = agg.by_session_position(**filters)
    if len(rows) < CORTE_SESION:
        return []

    temprano = [r for r in rows if r["position"] < CORTE_SESION]
    tarde = [r for r in rows if r["position"] >= CORTE_SESION]
    if not temprano or not tarde:
        return []

    def resumen(filas):
        rondas = sum(r["rounds"] for r in filas)
        kills = sum(r["kills"] for r in filas)
        return rondas, _winrate_junto(filas), (kills / rondas if rondas else 0)

    rondas_temprano, wr_temprano, kpr_temprano = resumen(temprano)
    rondas_tarde, wr_tarde, kpr_tarde = resumen(tarde)
    if min(rondas_temprano, rondas_tarde) < 30:
        return []

    if wr_temprano is None or wr_tarde is None:
        return []
    caida = wr_temprano - wr_tarde
    if caida < 10:
        return []

    kpr = ""
    if kpr_temprano and kpr_tarde < kpr_temprano * 0.8:
        kpr = f" Tus bajas por ronda también bajan, de {kpr_temprano:.2f} a {kpr_tarde:.2f}."

    return [
        _insight(
            "fatiga-sesion",
            "media" if caida >= 15 else "baja",
            f"De la {CORTE_SESION}a partida en adelante ganas {caida:.0f} puntos menos",
            f"Primeras {CORTE_SESION - 1} partidas de cada sesión: {wr_temprano:.0f}% de rondas "
            f"ganadas sobre {_rondas_del_winrate(*temprano)}. De la {CORTE_SESION}a en adelante: "
            f"{wr_tarde:.0f}% sobre {_rondas_del_winrate(*tarde)}.{kpr}",
            f"Fíjate un tope de {CORTE_SESION - 1} partidas por sesión, o corta cuando notes que "
            "la segunda derrota seguida vino sin que pasara nada raro. Seguir jugando cansado "
            "cuesta más MMR que cualquier error mecánico.",
            metric="winrate",
            value=round(wr_tarde, 1),
            baseline=round(wr_temprano, 1),
            sample=rondas_tarde,
        )
    ]


def _duelos_por_operador(**filters) -> list[dict]:
    """Operadores rivales contra los que pierdes mucho mas que tu promedio.

    Es la unica lectura por rival con muestra decente en ranked solo: la gente
    no se repite, los operadores si.
    """
    totals = agg.duel_totals(**filters)
    base = totals.get("winrate")
    if base is None or totals["duels"] < 60:
        return []
    rows = [
        r
        for r in agg.duels_by_operator(min_duels=8, **filters)
        if r.get("winrate") is not None and r["winrate"] <= base - 15
    ]
    if not rows:
        return []
    peor = min(rows, key=lambda r: (r["winrate"], -r["duels"]))
    return [
        _insight(
            "operador-rival",
            "media",
            f"Contra {peor['operator']} pierdes {peor['deaths']} de {peor['duels']} duelos",
            f"Ganas el {peor['winrate']:.0f}% de los duelos contra {peor['operator']}, "
            f"cuando tu promedio contra cualquiera es {base:.0f}%.",
            f"Revisa esas muertes: si te mata la utilidad de {peor['operator']} el problema es "
            "no limpiarla antes de entrar; si es duelo directo, es el ángulo desde el que "
            "tomas el contacto.",
            metric="winrate",
            value=peor["winrate"],
            baseline=base,
            sample=peor["duels"],
            scope=peor["operator"],
            # Duelos no filtra por operador rival: abre la tabla con los filtros de la barra
            target="/duelos",
        )
    ]


def _nemesis(**filters) -> list[dict]:
    """Un rival puntual que te gana siempre. En ranked solo casi nunca aplica."""
    totals = agg.duel_totals(**filters)
    base = totals.get("winrate")
    if base is None:
        return []
    rows = [
        r
        for r in agg.nemesis(min_duels=8, **filters)
        if r.get("winrate") is not None and r["winrate"] <= 25
    ]
    if not rows:
        return []
    peor = min(rows, key=lambda r: (r["winrate"], -r["duels"]))
    aperturas = ""
    if (peor["opening_duels"] or 0) >= 3 and (peor["opening_winrate"] or 0) < 50:
        aperturas = (
            f" {peor['opening_deaths']} de esos {peor['opening_duels']} fueron el primer "
            "duelo de la ronda."
        )
    return [
        _insight(
            "nemesis",
            "baja",
            f"{peor['username']} te gana {peor['deaths']} de {peor['duels']} duelos",
            f"Tu promedio contra cualquiera es {base:.0f}%; contra esta persona, "
            f"{peor['winrate']:.0f}%.{aperturas}",
            "Si te lo vuelves a cruzar, no tomes el primer contacto contra él: deja que "
            "alguien más abra y juega el trade.",
            metric="winrate",
            value=peor["winrate"],
            baseline=base,
            sample=peor["duels"],
            scope=peor["username"],
            target="/duelos",
        )
    ]


def _form(overall, **filters) -> list[dict]:
    series = agg.trend_by_match(limit=10, **filters)
    if len(series) < 6:
        return []
    recent = series[-5:]
    rounds = sum(r["rounds"] for r in recent)
    wr = _winrate_junto(recent)
    base = overall.get("winrate")
    if wr is None or base is None:
        return []
    if wr < base - 12:
        return [
            _insight(
                "bajon",
                "baja",
                f"Últimas 5 partidas: {wr:.0f}% de rondas ganadas",
                f"Tu promedio histórico es {base:.0f}%. Puede ser varianza o puede ser cansancio.",
                "Si son tres derrotas seguidas, corta la sesión. El tilt cuesta más MMR que "
                "cualquier error mecánico.",
                metric="winrate",
                value=round(wr, 1),
                baseline=base,
                sample=rounds,
            )
        ]
    if wr > base + 12:
        return [
            _insight(
                "racha",
                "positivo",
                f"Últimas 5 partidas: {wr:.0f}% de rondas ganadas",
                f"Vas {wr - base:+.0f} puntos sobre tu promedio.",
                "Aprovecha la racha, pero fíjate un tope de partidas para no devolverlo todo.",
                metric="winrate",
                value=round(wr, 1),
                baseline=base,
                sample=rounds,
            )
        ]
    return []
