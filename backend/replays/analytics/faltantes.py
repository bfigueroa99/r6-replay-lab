"""Que partidas tienen rondas sin importar, y cuales se sabe que faltan.

Es inventario y no una metrica: por eso vive fuera de `aggregates.py`, lee
todas las partidas y muestra tambien las excluidas.

Cada señal dice solo lo que el `.rec` deja afirmar. Un hueco en la numeracion y
un marcador que no arranca 0-0 son seguros; un marcador final que no cierra la
partida es una sospecha, porque una rendicion deja el mismo.
"""

from __future__ import annotations

from collections.abc import Iterable

from pydissect.constants import Y9S4

from ..models import Match, Round
from .aggregates import etiquetas_de_mapas
from .reglas_partida import regla_para, resultado


def huecos(numeros: Iterable[int]) -> list[int]:
    """Los numeros de ronda que faltan entre el menor y el mayor."""
    vistos = set(numeros)
    if not vistos:
        return []
    return [n for n in range(min(vistos), max(vistos)) if n not in vistos]


def faltan_al_principio(score_before: list | None, code_version: int) -> int:
    """Cuantas se jugaron antes de la ronda importada de numero mas bajo.

    No se mira si ese numero es 0 o 1, porque el formato usa los dos. Antes de
    Y9S4 el parser deja el marcador en 0 y no dice nada.
    """
    if code_version < Y9S4 or not score_before or len(score_before) != 2:
        return 0
    if any(type(puntos) is not int or puntos < 0 for puntos in score_before):
        return 0
    return sum(score_before)


def puede_faltar_el_final(match_type: str, code_version: int, mio: int, suyo: int) -> bool:
    """El marcador final no cierra la partida segun su regla; sin regla no se afirma.

    Se calcula y no se lee de `Match.won`, que puede ser de antes de la regla.
    """
    regla = regla_para(match_type, code_version)
    return regla is not None and resultado(mio, suyo, regla) is None


def partidas_con_rondas_que_faltan() -> list[dict]:
    """De la mas nueva a la mas vieja, en tres consultas."""
    rondas: dict[int, dict[int, list]] = {}
    for match_id, numero, marcador in Round.objects.order_by().values_list(
        "match_id", "number", "score_before"
    ):
        rondas.setdefault(match_id, {})[numero] = marcador

    encontradas = []
    for match in Match.objects.order_by("-played_at", "-id"):
        suyas = rondas.get(match.pk, {})
        faltan = {
            "rounds": len(suyas),
            "missing_start": (
                faltan_al_principio(suyas[min(suyas)], match.code_version) if suyas else 0
            ),
            # la misma etiqueta que la pestaña del detalle
            "missing_middle": [f"R{n + 1}" for n in huecos(suyas)],
            # sin ninguna ronda falta todo: hablar solo del final confundiria
            "maybe_end": bool(suyas) and puede_faltar_el_final(
                match.match_type, match.code_version, match.my_score, match.opponent_score
            ),
        }
        if not suyas or faltan["missing_start"] or faltan["missing_middle"] or faltan["maybe_end"]:
            encontradas.append((match, faltan))

    etiquetas = etiquetas_de_mapas({m.map_slug for m, _ in encontradas}, incluir_excluidas=True)
    return [
        {
            "id": match.pk,
            "played_at": match.played_at.isoformat(),
            "map": etiquetas.get((match.map_slug, match.map_id), match.map_name),
            "score": f"{match.my_score}-{match.opponent_score}",
            "won": match.won,
            "result": match.result,
            "excluded": match.excluded,
            "folder": match.folder,
            **faltan,
        }
        for match, faltan in encontradas
    ]
