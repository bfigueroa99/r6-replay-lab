"""Quien gano la ronda, sobre datos planos.

La cabecera trae ganador desde Y9S4, y a veces el marcador no alcanza. Las
reglas viven aca porque las usan dos caminos que tienen que dar lo mismo: el
parser (`events.round_end`) y `manage.py recompute`, que las rehace con lo que
guardo la base. El orden es marcador, feed, ronda siguiente; con ninguno la
ronda queda sin ganador (`docs/formato-rec.md`).
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from .constants import DEFENSE


def por_marcador(antes: Sequence[int], despues: Sequence[int]) -> int | None:
    """El unico equipo cuyo marcador sube en la ronda, `None` si no hay uno solo."""
    suben = [i for i in (0, 1) if antes[i] < despues[i]]
    return suben[0] if len(suben) == 1 else None


def por_eliminacion(
    equipos: Iterable[tuple[str, int]], muertos: set[str], roles: Sequence[str], hubo_plant: bool
) -> int | None:
    """El rival del unico equipo que el feed muestra muerto entero.

    Solo vale en bomba: lo filtra quien llama. `equipos` son pares (nick,
    equipo) y `muertos` un conjunto, porque el feed puede traer dos veces a la
    misma victima. Con los atacantes muertos despues de un plant no se sabe si
    exploto la bomba.
    """
    nicks: dict[int, set[str]] = {}
    for nick, equipo in equipos:
        nicks.setdefault(equipo, set()).add(nick)
    caidos = [i for i in (0, 1) if nicks.get(i) and nicks[i] <= muertos]
    if len(caidos) != 1:
        return None
    caido = caidos[0]
    if hubo_plant and roles[caido] != DEFENSE:
        return None
    return caido ^ 1


def por_ronda_siguiente(antes: Sequence[int], siguiente: Sequence[int]) -> int | None:
    """Quien gano, segun con que marcador arranca la ronda siguiente.

    Pide que uno suba exactamente 1 y el otro quede igual: un salto de dos, una
    baja o un 0-0 por campo ausente no dicen nada de esta ronda.
    """
    subidas = [siguiente[i] - antes[i] for i in (0, 1)]
    return subidas.index(1) if sorted(subidas) == [0, 1] else None
