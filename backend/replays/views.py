"""API JSON. Sin DRF a proposito: vistas de lectura y unos pocos POST locales."""

from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path

from django.conf import settings
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods, require_POST

import pydissect
from externo import ubisoft
from pydissect.constants import OPERATOR_SIDES

from . import ajustes, perfil_externo, unknowns
from . import export as exportador
from .analytics import aggregates as agg
from .analytics.coach import build_insights
from .analytics.faltantes import partidas_con_rondas_que_faltan
from .analytics.metrics import PLAYER_LEAVE, ventaja_maxima
from .analytics.narrative import describe_round
from .backup import backup_database
from .ingest import (
    esta_al_dia,
    find_match_folders,
    import_job,
    rondas_guardadas,
    start_import,
)
from .models import Event, ImportLog, Match, Player, Round, RoundPlayer, filtro_resultado
from .retag import retag

# --------------------------------------------------------------------- helpers


def _fecha(valor: str, *, fin_del_dia: bool = False) -> datetime | None:
    """Fecha de la query string. Una fecha sin hora es el dia completo.

    Sin esto `until=2026-09-08` significa la medianoche del 8 y deja fuera todo
    ese dia, que es justo lo contrario de lo que espera quien lo escribe.
    """
    try:
        fecha = datetime.fromisoformat(valor.strip())
    except ValueError:
        return None
    if fecha.tzinfo is not None:
        # Con USE_TZ=False la base guarda hora local ingenua y el ORM rechaza
        # un datetime con zona (500). Lo que sale de `toISOString()` trae `Z`.
        try:
            fecha = timezone.make_naive(fecha, timezone.get_default_timezone())
        except OverflowError:
            # Cerca de los limites de datetime el cambio de zona se sale del
            # rango; se ignora como cualquier fecha invalida en vez de un 500.
            return None
    if fin_del_dia and len(valor.strip()) == 10:
        return fecha.replace(hour=23, minute=59, second=59, microsecond=999999)
    return fecha


def _filters(request: HttpRequest) -> dict:
    out: dict = {}
    for key in ("side", "map", "operator", "site", "match_type", "gamemode"):
        value = request.GET.get(key)
        if value:
            out[key] = value
    if request.GET.get("ranked_only"):
        out["ranked_only"] = request.GET["ranked_only"].lower() in ("1", "true", "si", "yes")
    for key, hasta_el_final in (("since", False), ("until", True)):
        value = request.GET.get(key)
        if value:
            fecha = _fecha(value, fin_del_dia=hasta_el_final)
            if fecha is not None:
                out[key] = fecha
    session = request.GET.get("session")
    if session not in (None, ""):
        out["session"] = session
    days = request.GET.get("days")
    if days and "since" not in out:
        try:
            from datetime import timedelta

            out["since"] = datetime.now() - timedelta(days=int(days))
        except (ValueError, OverflowError):
            # Un numero absurdo desborda timedelta o la resta; se ignora como
            # cualquier otro valor invalido en vez de dar 500.
            pass
    return out


def _int_param(request: HttpRequest, key: str, default: int, *, minimum: int, maximum: int) -> int:
    """Entero de la query string, acotado al rango. Si no es valido, el default.

    El acotado no es cosmetico: sin el, un `?limit=-1` termina como slice
    negativo en el ORM y Django responde 500.
    """
    raw = request.GET.get(key)
    if raw:
        try:
            default = int(raw)
        except ValueError:
            pass
    return max(minimum, min(default, maximum))


def _min_rounds(request: HttpRequest, default: int | None = None) -> int:
    fallback = default if default is not None else settings.MIN_ROUNDS_DEFAULT
    return _int_param(request, "min_rounds", fallback, minimum=1, maximum=10_000)


def _ok(payload: dict, status: int = 200) -> JsonResponse:
    return JsonResponse(payload, status=status, json_dumps_params={"ensure_ascii": False})


def _es_json(request: HttpRequest) -> bool:
    """Todos los POST de la API exigen JSON de verdad: `/api/import/`,
    `/api/overrides/`, `/api/players/<id>/ubisoft/`, `/api/settings/`,
    `/api/backup/` y `/api/matches/<id>/exclude/`.

    Son `csrf_exempt` porque la app es local y sin sesiones, pero un formulario
    de cualquier pagina abierta en el navegador puede postear a 127.0.0.1. Lo
    que no puede es mandar `application/json` sin un preflight que Django no
    contesta, asi que exigirlo cierra esa puerta sin meter tokens.
    """
    return request.content_type == "application/json"


def _cuerpo_json(request: HttpRequest) -> tuple[object, JsonResponse | None]:
    """El JSON del cuerpo de un POST, o la respuesta 400 que lo rechaza.

    `ValueError` y no solo `JSONDecodeError`: un cuerpo con bytes que no son
    UTF-8 falla antes, al decodificar. Y un `"\\ud800"` es JSON valido que al
    cargarlo deja un surrogate suelto: no se puede escribir en el `.env` ni
    devolver en el mensaje de error (la respuesta daba 500), asi que se corta
    aca para todos los POST.
    """
    try:
        payload = json.loads(request.body or b"{}")
        json.dumps(payload, ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError:
        return None, _ok({"error": "el cuerpo trae texto que no es Unicode válido"}, status=400)
    except ValueError:
        return None, _ok({"error": "el cuerpo no es JSON valido"}, status=400)
    return payload, None


# --------------------------------------------------------------------- generales


@require_GET
def health(request: HttpRequest) -> JsonResponse:
    me = Player.objects.filter(is_me=True).first()
    return _ok(
        {
            "ok": True,
            "parser_version": pydissect.__version__,
            "replay_dir": settings.REPLAY_DIR,
            "replay_dir_exists": Path(settings.REPLAY_DIR).is_dir(),
            "trade_window": settings.TRADE_WINDOW_SECONDS,
            "replay_dir_folders": len(find_match_folders(settings.REPLAY_DIR)),
            "player": me.username if me else None,
            "player_id": me.id if me else None,
            "ubisoft_configurado": perfil_externo.configurado(),
            "matches": Match.objects.count(),
            "rounds": Round.objects.count(),
            "last_import": _import_log_row(ImportLog.objects.first()),
        }
    )


def _opciones_de_mapa() -> list[dict]:
    """Mapas del selector, con sus versiones solo si el slug tiene dos o mas.

    Con una sola version, la opcion del mapa ya la elige: listarla aparte
    duplicaria cada fila del selector.
    """
    mapas: dict[str, dict] = {}
    filas = list(
        agg.partidas_contables()
        .values("map_slug", "map_name", "map_id")
        .distinct()
        .order_by("map_name", "map_id")
    )
    etiquetas = agg.etiquetas_de_version(filas)
    for fila in filas:
        mapa = mapas.setdefault(
            fila["map_slug"],
            {"map_slug": fila["map_slug"], "map_name": fila["map_name"], "ids": set()},
        )
        mapa["ids"].add(fila["map_id"])
    salida = []
    for mapa in sorted(mapas.values(), key=lambda m: (m["map_name"], m["map_slug"])):
        ids = mapa.pop("ids")
        # por id y no por etiqueta: "Y10" quedaria antes que "Y7"
        mapa["versions"] = (
            [{"map_id": i, "label": etiquetas[(mapa["map_slug"], i)]} for i in sorted(ids)]
            if len(ids) > 1
            else []
        )
        salida.append(mapa)
    return salida


@require_GET
def filter_options(request: HttpRequest) -> JsonResponse:
    qs = agg.base_queryset()
    return _ok(
        {
            "maps": _opciones_de_mapa(),
            "operators": sorted(
                {o for o in qs.values_list("operator", flat=True).distinct() if o}
            ),
            "sites": sorted(
                {s for s in qs.values_list("round__site", flat=True).distinct() if s}
            ),
            "match_types": sorted(
                {
                    m
                    for m in agg.partidas_contables()
                    .values_list("match_type", flat=True)
                    .distinct()
                    if m
                }
            ),
            "gamemodes": sorted(
                {g for g in Match.objects.values_list("gamemode", flat=True).distinct() if g}
            ),
            "sides": ["Attack", "Defense"],
            "sessions": agg.session_options(),
        }
    )


@require_GET
def overview(request: HttpRequest) -> JsonResponse:
    filters = _filters(request)
    payload = agg.overview(**filters)
    payload["data_health"] = agg.data_health(**filters)
    # va en la vista y no en agg.overview: el coach la llama y no usa records
    payload["records"] = agg.personal_records(**filters)
    # tambien en la vista: el coach llama a agg.overview y no usa el resumen
    payload["matches_summary"] = agg.matches_summary(**filters)
    payload["filters"] = {k: str(v) for k, v in filters.items()}
    return _ok(payload)


@require_GET
def coach(request: HttpRequest) -> JsonResponse:
    return _ok(build_insights(**_filters(request)))


@require_GET
def positioning(request: HttpRequest) -> JsonResponse:
    return _ok(agg.positioning(
        min_rounds=_min_rounds(request, agg.POSICION_MIN_RONDAS), **_filters(request)
    ))


@require_GET
def site_after_loss(request: HttpRequest) -> JsonResponse:
    return _ok(agg.site_after_loss(**_filters(request)))


@require_GET
def defense_opener(request: HttpRequest) -> JsonResponse:
    return _ok(agg.defense_opener(**_filters(request)))


@require_GET
def spawn_after_result(request: HttpRequest) -> JsonResponse:
    return _ok(agg.spawn_after_result(**_filters(request)))


@require_GET
def operators(request: HttpRequest) -> JsonResponse:
    filters = _filters(request)
    return _ok({"operators": agg.by_operator(min_rounds=_min_rounds(request, 1), **filters)})


@require_GET
def operators_by_site(request: HttpRequest) -> JsonResponse:
    return _ok(agg.operator_by_site(
        min_rounds=_min_rounds(request, agg.OPERADOR_SITIO_MIN_RONDAS), **_filters(request)
    ))


@require_GET
def operators_pool(request: HttpRequest) -> JsonResponse:
    return _ok(agg.operator_pool(_catalogo_operadores(), **_filters(request)))


@require_GET
def operators_after_result(request: HttpRequest) -> JsonResponse:
    return _ok(agg.operator_after_result(**_filters(request)))


def _catalogo_operadores() -> list[dict]:
    """Todos los operadores conocidos con su lado, para la ruleta.

    Parte de la tabla del parser y le suma los que aparecen en las rondas
    importadas: un operador de una temporada mas nueva que el parser, etiquetado
    via overrides, ya trae el lado resuelto por mayoria de su equipo.
    """
    lados = dict(OPERATOR_SIDES)
    vistos = (
        RoundPlayer.objects.exclude(operator="")
        .exclude(operator__startswith=unknowns.UNKNOWN_PREFIX)
        .exclude(side="")
        .values_list("operator", "side")
        .distinct()
    )
    for nombre, lado in vistos:
        lados.setdefault(nombre, lado)
    return [{"name": nombre, "side": lados[nombre]} for nombre in sorted(lados, key=str.lower)]


@require_GET
def operator_catalog(request: HttpRequest) -> JsonResponse:
    return _ok({"operators": _catalogo_operadores()})


@require_GET
def trends(request: HttpRequest) -> JsonResponse:
    filters = _filters(request)
    limit = _int_param(request, "limit", 40, minimum=1, maximum=200)
    return _ok(
        {
            "by_day": agg.trend_by_day(**filters),
            "by_match": agg.trend_by_match(
                limit=limit, ventana=agg.VENTANA_TENDENCIA, **filters
            ),
            "match_window": agg.VENTANA_TENDENCIA,
            "by_round_number": agg.by_round_number(**filters),
            "by_half": agg.by_half(**filters),
            "by_overtime_side": agg.by_overtime_side(**filters),
            "by_overtime_start_side": agg.by_overtime_start_side(**filters),
            "by_half_opener": agg.by_half_opener(**filters),
            "by_half_closer": agg.by_half_closer(**filters),
            "by_previous_round": agg.by_previous_round(**filters),
            "by_score_state": agg.by_score_state(**filters),
            "by_match_point": agg.by_match_point(**filters),
            "comebacks": agg.comebacks(**filters),
            "by_margin": agg.by_margin(**filters),
            "round_endings": agg.round_endings(**filters),
            "by_round_length": agg.by_round_length(**filters),
            "by_start_side": agg.by_start_side(**filters),
            "by_gamemode": agg.by_gamemode(**filters),
            "by_season": agg.by_season(**filters),
            "by_start_side_map": agg.by_start_side_map(**filters),
            "by_hour": agg.by_hour(**filters),
            "by_weekday": agg.by_weekday(**filters),
            "deaths_by_time": agg.deaths_by_time(**filters),
            "kills_by_time": agg.kills_by_time(**filters),
            "death_timing": agg.death_timing(**filters),
            "opening_timing": agg.opening_timing(**filters),
            "lobby_rank": agg.lobby_rank(**filters),
        }
    )


@require_GET
def lost_alive(request: HttpRequest) -> JsonResponse:
    # Endpoint propio y no dentro de `trends`: ese payload ya es grande y lo
    # comparten varios paneles de Tendencias.
    return _ok(agg.lost_alive(**_filters(request)))


@require_GET
def round_search(request: HttpRequest) -> JsonResponse:
    return _ok(
        agg.find_rounds(
            kind=request.GET.get("kind"),
            result=request.GET.get("result"),
            limit=_int_param(request, "limit", 50, minimum=1, maximum=200),
            offset=_int_param(request, "offset", 0, minimum=0, maximum=1_000_000),
            **_filters(request),
        )
    )


@require_GET
def sites_by_side(request: HttpRequest) -> JsonResponse:
    # aparte de `trends` por lo mismo que `lost_alive`
    return _ok(agg.by_site_side(**_filters(request)))


@require_GET
def first_kill(request: HttpRequest) -> JsonResponse:
    # aparte de `trends` por lo mismo que `lost_alive`
    return _ok(agg.first_kill_by_map(**_filters(request)))


@require_GET
def maps_weekly(request: HttpRequest) -> JsonResponse:
    # aparte de `trends` por lo mismo que `lost_alive`
    return _ok(agg.maps_by_week(**_filters(request)))


@require_GET
def teammates(request: HttpRequest) -> JsonResponse:
    filters = _filters(request)
    min_rounds = _min_rounds(request, 10)
    return _ok(
        {
            "synergy": agg.teammate_synergy(min_rounds=min_rounds, **filters),
            "synergy_by_side": agg.teammate_synergy_by_side(min_rounds=min_rounds, **filters),
            "avenge_chances": agg.avenge_chances(**filters),
            "clutches": agg.clutch_detail(**filters),
            "clutch_conversion": agg.clutch_conversion(**filters),
            "clutch_silent": agg.clutch_silent(**filters),
            "clutch_by_site": agg.clutch_by_site(**filters),
            "clutch_by_operator": agg.clutch_by_operator(**filters),
            "first_down": agg.first_teammate_death(**filters),
            "by_stack": agg.by_stack(**filters),
            "teamkills": agg.teamkills(**filters),
            "teammate_clutches": agg.teammate_clutches(**filters),
            "won_without_me": agg.won_without_me(**filters),
            "alive_in_losses": agg.alive_in_losses(**filters),
        }
    )


@require_GET
def player_detail(request: HttpRequest, pk: int) -> JsonResponse:
    """Perfil de un companero o rival dentro de tus partidas."""
    payload = agg.player_profile(pk, **_filters(request))
    if payload is None:
        return _ok({"error": "jugador no encontrado"}, status=404)
    payload["externo"] = perfil_externo.resumen(Player.objects.get(pk=pk))
    return _ok(payload)


@csrf_exempt
@require_POST
def player_ubisoft(request: HttpRequest, pk: int) -> JsonResponse:
    """Trae rango y temporada desde la API de Ubisoft y los deja guardados.

    Es POST porque sale a internet y escribe la base: un GET que hace eso lo
    dispara cualquier prefetch del navegador. El chequeo de JSON va antes del
    404 y de `configurado()`: una pagina ajena no puede sondear que ids
    existen ni si hay cuenta configurada.
    """
    if not _es_json(request):
        return _ok({"error": "se esperaba application/json"}, status=415)
    player = Player.objects.filter(pk=pk).first()
    if player is None:
        return _ok({"error": "jugador no encontrado"}, status=404)
    if not perfil_externo.configurado():
        return _ok(
            {"error": "Falta configurar UBI_EMAIL y UBI_PASSWORD en el .env."}, status=400
        )
    if not perfil_externo.consultable(player):
        return _ok(
            {"error": "Este jugador no trae profileID en el replay; no hay a quién consultar."},
            status=400,
        )
    try:
        perfil_externo.actualizar(player)
    except ubisoft.ErrorUbisoft as exc:
        return _ok({"error": str(exc)}, status=502)
    return _ok(perfil_externo.resumen(player)["ubisoft"])


@require_GET
def compare(request: HttpRequest) -> JsonResponse:
    """Progreso: el periodo reciente contra el anterior, o contra todo el resto."""
    by = "days" if request.GET.get("by") == "days" else "matches"
    n = _int_param(request, "n", 30 if by == "days" else 10, minimum=1, maximum=365)
    min_rounds = _int_param(
        request, "min_rounds", agg.COMPARE_MIN_ROUNDS, minimum=1, maximum=10_000
    )
    min_rows = _int_param(
        request, "min_rows", agg.COMPARE_MIN_ROUNDS_FILA, minimum=1, maximum=10_000
    )
    against = "rest" if request.GET.get("against") == "rest" else "previous"
    return _ok(
        agg.compare_periods(
            by=by,
            n=n,
            min_rounds=min_rounds,
            min_rows=min_rows,
            against=against,
            **_filters(request),
        )
    )


@require_GET
def sessions(request: HttpRequest) -> JsonResponse:
    """Sesiones de juego y como se mueve el rendimiento dentro de una."""
    filters = _filters(request)
    return _ok(
        {
            "gap_minutes": settings.SESSION_GAP_MINUTES,
            "sessions": agg.sessions(**filters),
            "by_position": agg.by_session_position(**filters),
            "by_losing_streak": agg.by_losing_streak(**filters),
        }
    )


@require_GET
def duels(request: HttpRequest) -> JsonResponse:
    """Duelos: contra quien y contra que operadores ganas y pierdes."""
    filters = _filters(request)
    min_duels = _int_param(request, "min_duels", 3, minimum=1, maximum=1000)
    min_matches = _int_param(request, "min_matches", 2, minimum=1, maximum=1000)
    return _ok(
        {
            "totals": agg.duel_totals(**filters),
            # Fuera de `totals` porque ese dict lo comparte el coach; sin las
            # rondas la pagina no distingue "filtro vacio" de "rondas sin duelos".
            "rounds": agg.base_queryset(**filters).count(),
            "nemesis": agg.nemesis(min_duels=min_duels, **filters),
            "operators": agg.duels_by_operator(min_duels=min_duels, **filters),
            # el mismo selector de muestra manda en las dos tablas de operador
            "opening_operators": agg.openings_by_operator(min_openings=min_duels, **filters),
            "faced": agg.rounds_vs_operator(
                min_rounds=_int_param(request, "min_rounds", 10, minimum=1, maximum=10_000),
                **filters,
            ),
            "rivals": agg.repeated_rivals(min_matches=min_matches, **filters),
            "rival_stacks": agg.rival_stacks(min_matches=min_matches, **filters),
            "headshot_deaths": agg.headshot_deaths(**filters),
            "headshot_operators": agg.headshot_deaths_by_operator(min_deaths=min_duels, **filters),
        }
    )


@require_GET
def death_state(request: HttpRequest) -> JsonResponse:
    # Endpoint propio y no dentro de `duels`: es un panel aparte de Duelos.
    return _ok(agg.death_state(**_filters(request)))


@require_GET
def kill_state(request: HttpRequest) -> JsonResponse:
    return _ok(agg.kill_state(**_filters(request)))


@require_GET
def closing_kills(request: HttpRequest) -> JsonResponse:
    # Endpoint propio, como Estado al matar: `/api/duels/` ya es grande.
    return _ok(agg.closing_kills(**_filters(request)))


@require_GET
def rival_clutches(request: HttpRequest) -> JsonResponse:
    return _ok(agg.rival_clutches(**_filters(request)))


@require_GET
def thrown_advantage(request: HttpRequest) -> JsonResponse:
    return _ok(agg.thrown_advantage(**_filters(request)))


@require_GET
def win_by_alive(request: HttpRequest) -> JsonResponse:
    return _ok(agg.win_by_alive(**_filters(request)))


# --------------------------------------------------------------------- partidas


@require_GET
def match_list(request: HttpRequest) -> JsonResponse:
    limit = _int_param(request, "limit", 50, minimum=1, maximum=200)
    offset = _int_param(request, "offset", 0, minimum=0, maximum=1_000_000)

    qs = agg.match_queryset(**_filters(request))
    resultado = filtro_resultado(request.GET.get("result", ""))
    if resultado is not None:
        qs = qs.filter(resultado)
    # el orden del modelo no desempata partidas con la misma fecha; el detalle
    # navega con (played_at, id) y el listado tiene que mostrar el mismo orden.
    # Va aca y no en match_queryset: otros lo agregan con values().annotate() y
    # un order_by explicito entraria al GROUP BY
    qs = qs.order_by("-played_at", "-id")
    total = qs.count()
    page = list(qs[offset : offset + limit])

    # Solo se agregan las partidas de esta pagina: agregar todo el historial
    # para mostrar 50 filas escanea la tabla entera en cada request.
    mine = {
        row["round__match_id"]: row
        for row in RoundPlayer.objects.filter(is_me=True, round__match__in=page)
        .values("round__match_id")
        # el alias no puede llamarse `kills`: el F("kills") del rating lo
        # resolveria contra la anotacion (un agregado) en vez del campo
        .annotate(
            kills_sum=Sum("kills"),
            deaths=Count("id", filter=Q(died=True)),
            rounds=Count("id"),
            opening_kills=Count("id", filter=Q(opening_kill=True)),
            opening_deaths=Count("id", filter=Q(opening_death=True)),
            rating_points=Avg(agg.rating_points_expr()),
        )
    }
    baseline = agg.rating_baseline()
    # una consulta por pagina y no por fila; el get cubre una partida borrada
    # despues de leer la pagina
    etiquetas = agg.etiquetas_de_mapas({m.map_slug for m in page}, incluir_excluidas=True)

    # La tira es de la partida entera: sale de Round (una partida sin tu fila
    # igual tiene rondas) y no lee los filtros de lado, operador ni sitio. Una
    # sola consulta para la pagina; el order_by explicito evita el JOIN que
    # agrega el ordering de Round (match__played_at).
    tiras: dict[int, list[dict]] = {m.id: [] for m in page}
    for match_id, number, won, side, overtime in (
        Round.objects.filter(match__in=page)
        .order_by("match_id", "number")
        .values_list("match_id", "number", "my_team_won", "my_side", "overtime_number")
    ):
        tiras[match_id].append(
            {"number": number, "won": won, "side": side, "overtime": overtime > 0}
        )

    rows = []
    for match in page:
        stats = mine.get(match.id, {})
        rows.append(
            {
                "id": match.id,
                "match_id": match.match_id,
                "folder": match.folder,
                "played_at": match.played_at.isoformat(),
                "map": etiquetas.get((match.map_slug, match.map_id), match.map_name),
                "map_slug": match.map_slug,
                "match_type": match.match_type,
                "gamemode": match.gamemode,
                "score": f"{match.my_score}-{match.opponent_score}",
                "my_score": match.my_score,
                "opponent_score": match.opponent_score,
                "won": match.won,
                "result": match.result,
                "excluded": match.excluded,
                "rounds": match.rounds_count,
                "strip": tiras.get(match.id, []),
                "my_kills": stats.get("kills_sum") or 0,
                "my_deaths": stats.get("deaths") or 0,
                "my_opening_kills": stats.get("opening_kills") or 0,
                "my_opening_deaths": stats.get("opening_deaths") or 0,
                "my_rating": (
                    round(stats["rating_points"] / baseline, 2)
                    if baseline and stats.get("rating_points")
                    else None
                ),
            }
        )
    return _ok({"total": total, "limit": limit, "offset": offset, "matches": rows})


@require_GET
def match_detail(request: HttpRequest, pk: int) -> JsonResponse:
    try:
        match = Match.objects.get(pk=pk)
    except Match.DoesNotExist:
        return _ok({"error": "partida no encontrada"}, status=404)

    # historial completo, sin filtros y con las excluidas: navegar no es agregar
    anterior = (
        Match.objects.filter(
            Q(played_at__lt=match.played_at) | Q(played_at=match.played_at, id__lt=match.id)
        )
        .order_by("-played_at", "-id")
        .values_list("id", flat=True)
        .first()
    )
    siguiente = (
        Match.objects.filter(
            Q(played_at__gt=match.played_at) | Q(played_at=match.played_at, id__gt=match.id)
        )
        .order_by("played_at", "id")
        .values_list("id", flat=True)
        .first()
    )

    rounds = []
    for rnd in match.rounds.prefetch_related("players__player", "events").all():
        players = [
            {
                "username": rp.username,
                "player_id": rp.player_id,
                "team_index": rp.team_index,
                "side": rp.side,
                "is_me": rp.is_me,
                "operator": rp.operator,
                "spawn": rp.spawn,
                "kills": rp.kills,
                "died": rp.died,
                "headshots": rp.headshots,
                "hs_pct": round(rp.headshot_percentage, 1) if rp.kills else None,
                "one_vx": rp.one_vx,
                "opening_kill": rp.opening_kill,
                "opening_death": rp.opening_death,
                "entry_kill": rp.entry_kill,
                "trade_kills": rp.trade_kills,
                "was_traded": rp.was_traded,
                "untraded_death": rp.untraded_death,
                "death_clock": rp.death_clock,
                "death_elapsed": rp.death_elapsed,
                "survived": rp.survived,
                "kst": rp.kst,
                "won": rp.won,
            }
            for rp in rnd.players.all()
        ]
        events = [
            {
                "order": e.order,
                "kind": e.kind,
                "clock": e.clock,
                "clock_raw": e.clock_raw,
                "elapsed": e.elapsed,
                "actor": e.actor_name,
                "target": e.target_name,
                "headshot": e.headshot,
                "operator": e.operator,
                "message": e.message,
                "traded": e.traded,
            }
            for e in rnd.events.all()
        ]
        # La misma llamada que `aggregates.thrown_advantage` (Duelos), con lo ya
        # prefetcheado: el detalle marca las mismas rondas tiradas sin consultas extra.
        # El umbral (`>= 1`, perdida) lo aplica el frontend, como el de Duelos.
        jugadores = list(rnd.players.all())
        team_of = {rp.player_id: rp.team_index for rp in jugadores if rp.player_id}
        mia = next((rp for rp in jugadores if rp.is_me), None)
        feed = [
            {"kind": e.kind, "actor": e.actor_id, "target": e.target_id, "clock": e.clock}
            for e in rnd.events.all()
            if e.kind in (Event.KILL, Event.DEATH, PLAYER_LEAVE)
        ]
        datos = {
            "number": rnd.number,
            # la misma regla que la tira de /api/matches/, asi el detalle y el listado no discrepan
            "overtime": rnd.overtime_number > 0,
            "max_advantage": ventaja_maxima(feed, team_of, mia.team_index) if mia else None,
            "label": f"R{rnd.number + 1}",
            "site": rnd.site,
            "my_side": rnd.my_side,
            "my_team_won": rnd.my_team_won,
            "win_condition": rnd.win_condition,
            "win_condition_certain": rnd.win_condition_certain,
            "score_before": rnd.score_before,
            "score_after": rnd.score_after,
            "clock_start": rnd.clock_start,
            "clock_end": rnd.clock_end,
            "duration": rnd.duration,
            "possible_plant": rnd.possible_plant,
            "teams": rnd.teams,
            "players": players,
            "events": events,
        }
        datos["summary"] = describe_round(datos)
        rounds.append(datos)

    rachas = agg.rachas_de_rondas([(r["number"], r["my_team_won"]) for r in rounds])
    scoreboard = _match_scoreboard(match)
    team_trades = _trades_por_equipo(rounds, match.my_team_index)
    # la partida se muestra completa aunque este excluida
    baseline = agg.rating_baseline()
    my_totals = agg.totals(RoundPlayer.objects.filter(is_me=True, round__match=match), baseline)
    etiquetas = agg.etiquetas_de_mapas({match.map_slug}, incluir_excluidas=True)

    return _ok(
        {
            "match": {
                "id": match.id,
                "match_id": match.match_id,
                "folder": match.folder,
                "played_at": match.played_at.isoformat(),
                "map": etiquetas.get((match.map_slug, match.map_id), match.map_name),
                "match_type": match.match_type,
                "gamemode": match.gamemode,
                "game_version": match.game_version,
                "prev_id": anterior,
                "next_id": siguiente,
                "score": f"{match.my_score}-{match.opponent_score}",
                "my_score": match.my_score,
                "opponent_score": match.opponent_score,
                "won": match.won,
                "result": match.result,
                "excluded": match.excluded,
                "my_team_index": match.my_team_index,
                "warnings": match.warnings,
            },
            "rounds": rounds,
            "round_streaks": {clave: _racha_con_etiqueta(r) for clave, r in rachas.items()},
            "scoreboard": scoreboard,
            "team_trades": team_trades,
            "phases": agg.fases_de_partida(rounds, match.my_team_index),
            "rival_stacks": agg.rival_stacks_de_partida(match.id),
            "my_totals": my_totals,
            "map_average": agg.media_del_mapa(match, baseline),
            "sites": agg.sitios_de_partida(match, rounds),
        }
    )


@csrf_exempt
@require_POST
def match_exclude(request: HttpRequest, pk: int) -> JsonResponse:
    """Saca o devuelve una partida de todos los agregados. No borra nada."""
    if not _es_json(request):
        return _ok({"error": "se esperaba application/json"}, status=415)
    if not Match.objects.filter(pk=pk).exists():
        return _ok({"error": "partida no encontrada"}, status=404)
    try:
        body = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        body = None
    excluded = body.get("excluded") if isinstance(body, dict) else None
    if not isinstance(excluded, bool):
        return _ok({"error": "excluded tiene que ser true o false"}, status=400)
    # update y no save: save tocaria parsed_at (auto_now), que dice cuando se parseo
    Match.objects.filter(pk=pk).update(excluded=excluded)
    return _ok({"id": pk, "excluded": excluded})


def _racha_con_etiqueta(racha: dict | None) -> dict | None:
    if racha is None:
        return None
    return {"length": racha["length"], "from_round_label": f"R{racha['from_number'] + 1}"}


def _trades_por_equipo(rounds: list[dict], my_team_index: int) -> dict:
    """Muertes tradeadas y sin trade de cada equipo, sumando lo que dejo el import.

    Recorre las rondas ya armadas para la respuesta: cero queries y nada se
    recalcula, asi cuadra con las columnas *Trades* y *Sin trade* del
    scoreboard. "Tu equipo" se resuelve por ronda (el `team_index` de tu
    fila) porque el indice no esta garantizado fijo en toda la partida; sin tu
    fila en la ronda, vale el de la partida.
    """
    totales = {
        lado: {"deaths": 0, "traded_deaths": 0, "untraded_deaths": 0, "trade_kills": 0}
        for lado in ("mine", "rival")
    }
    for ronda in rounds:
        jugadores = ronda["players"]
        yo = next((p for p in jugadores if p["is_me"]), None)
        mio = yo["team_index"] if yo else my_team_index
        for p in jugadores:
            t = totales["mine" if p["team_index"] == mio else "rival"]
            if p["died"]:
                t["deaths"] += 1
                # Filtrado por `died`: una fila rara con `was_traded` sin
                # muerte no puede descuadrar tradeadas + sin trade == muertes.
                if p["was_traded"]:
                    t["traded_deaths"] += 1
            if p["untraded_death"]:
                t["untraded_deaths"] += 1
            t["trade_kills"] += p["trade_kills"] or 0
    for t in totales.values():
        t["untraded_pct"] = (
            round(t["untraded_deaths"] / t["deaths"] * 100, 1) if t["deaths"] else None
        )
    return totales


def _match_scoreboard(match: Match) -> list[dict]:
    rows = (
        RoundPlayer.objects.filter(round__match=match)
        .values("player_id", "username", "team_index", "is_me")
        # Antes del annotate de abajo: su alias `kills=Sum("kills")` pisa el
        # campo en los `Q(kills=...)` que vengan despues y SQLite revienta con
        # "misuse of aggregate function".
        .annotate(**agg.MULTIKILLS)
        .annotate(
            rounds=Count("id"),
            kills=Sum("kills"),
            deaths=Count("id", filter=Q(died=True)),
            headshots=Sum("headshots"),
            opening_kills=Count("id", filter=Q(opening_kill=True)),
            opening_deaths=Count("id", filter=Q(opening_death=True)),
            trade_kills=Sum("trade_kills"),
            untraded_deaths=Count("id", filter=Q(untraded_death=True)),
            clutches=Count("id", filter=Q(one_vx__gt=0)),
            kst_rounds=Count("id", filter=Q(kst=True)),
        )
        .order_by("team_index", "-kills")
    )
    out = []
    for r in rows:
        row = dict(r)
        kills = row.get("kills") or 0
        row["kd"] = round(kills / row["deaths"], 2) if row["deaths"] else None
        row["hs_pct"] = round((row.get("headshots") or 0) / kills * 100, 1) if kills else None
        row["kst_pct"] = (
            round(row["kst_rounds"] / row["rounds"] * 100, 1) if row["rounds"] else None
        )
        out.append(row)
    return out


# --------------------------------------------------------------------- export


@require_GET
def export_table(request: HttpRequest) -> HttpResponse | JsonResponse:
    """Baja un agregado como CSV. Sin `table`, lista los disponibles.

    CSV estandar (coma, punto decimal, sin BOM) porque este es el camino de
    scripting; el boton de la UI arma el suyo pensado para Excel en espanol.
    `sep=;` fuerza punto y coma si hace falta.
    """
    table = request.GET.get("table", "")
    if not table:
        return _ok({"tables": exportador.table_names()})
    if table not in exportador.TABLES:
        return _ok(
            {"error": f"tabla desconocida: {table}", "tables": exportador.table_names()},
            status=400,
        )

    titulo, _ = exportador.TABLES[table]
    rows = exportador.export(table, **_filters(request))
    delimiter = ";" if request.GET.get("sep") == ";" else ","

    response = HttpResponse(
        exportador.to_csv(rows, delimiter, exportador.COLUMNAS.get(table)),
        content_type="text/csv; charset=utf-8",
    )
    nombre = f"r6-{titulo}-{date.today():%Y%m%d}.csv"
    response["Content-Disposition"] = f'attachment; filename="{nombre}"'
    return response


# --------------------------------------------------------------------- etiquetas


@require_GET
def unknown(request: HttpRequest) -> JsonResponse:
    """IDs que el parser no supo nombrar, con las pistas para identificarlos."""
    return _ok(
        {
            "maps": unknowns.unknown_maps(),
            "operators": unknowns.unknown_operators(),
            "gamemodes": unknowns.unknown_gamemodes(),
            "match_types": unknowns.unknown_match_types(),
            "overrides_path": str(unknowns.overrides_path()),
        }
    )


@csrf_exempt
@require_POST
def save_overrides(request: HttpRequest) -> JsonResponse:
    """Guarda etiquetas en overrides.json y reetiqueta lo ya importado.

    Escribe un archivo del disco, asi que valida antes de tocar nada: la app es
    local, pero eso no es excusa para dejar entrar cualquier cosa.
    """
    if not _es_json(request):
        return _ok({"error": "se esperaba application/json"}, status=415)
    payload, rechazo = _cuerpo_json(request)
    if rechazo is not None:
        return rechazo
    if not isinstance(payload, dict):
        return _ok({"error": "se esperaba un objeto JSON"}, status=400)

    try:
        maps = unknowns.clean_labels(payload.get("maps"))
        operators = unknowns.clean_labels(payload.get("operators"))
        gamemodes = unknowns.clean_labels(payload.get("gamemodes"))
        match_types = unknowns.clean_labels(payload.get("match_types"))
    except unknowns.LabelError as exc:
        return _ok({"error": str(exc)}, status=400)

    if not (maps or operators or gamemodes or match_types):
        return _ok({"error": "no mandaste ninguna etiqueta"}, status=400)

    unknowns.write_overrides(maps, operators, gamemodes, match_types)
    # retag recarga el cache de overrides, que si no queda viejo hasta reiniciar
    result = retag()
    return _ok(
        {
            "saved": {
                "maps": maps,
                "operators": operators,
                "gamemodes": gamemodes,
                "match_types": match_types,
            },
            "matches": result.matches,
            "round_players": result.round_players,
            "changes": [
                {"kind": c.kind, "old": c.old, "new": c.new, "rows": c.rows}
                for c in result.changes
            ],
        }
    )


# --------------------------------------------------------------------- ajustes


@csrf_exempt
@require_http_methods(["GET", "POST"])
def app_settings(request: HttpRequest) -> JsonResponse:
    """La configuracion que se cambia desde la app: carpeta e importacion automatica.

    El POST manda solo lo que cambia (`{"replay_dir": ...}`, `{"auto_import":
    false}`), lo escribe en el `.env` y lo aplica sin reiniciar. Devuelve el
    estado completo, igual que el GET.
    """
    if request.method == "POST":
        if not _es_json(request):
            return _ok({"error": "se esperaba application/json"}, status=415)
        payload, rechazo = _cuerpo_json(request)
        if rechazo is not None:
            return rechazo
        try:
            ajustes.aplicar(payload)
        except ajustes.AjusteInvalido as exc:
            return _ok({"error": str(exc)}, status=400)
        except OSError as exc:
            return _ok({"error": f"No se pudo guardar {settings.ENV_FILE}: {exc}"}, status=500)
    return _ok(ajustes.estado())


@csrf_exempt
@require_POST
def make_backup(request: HttpRequest) -> JsonResponse:
    """Copia de la base ahora mismo, la misma que `manage.py backup`."""
    if not _es_json(request):
        return _ok({"error": "se esperaba application/json"}, status=415)
    try:
        result = backup_database()
    except FileNotFoundError as exc:
        return _ok({"error": str(exc)}, status=409)
    return _ok(
        {
            "name": result.path.name,
            "size": result.size,
            "removed": [p.name for p in result.removed],
            "backups": ajustes.copias(),
        }
    )


# --------------------------------------------------------------------- import


@csrf_exempt
@require_POST
def run_import(request: HttpRequest) -> JsonResponse:
    """Lanza la importacion en segundo plano y vuelve enseguida.

    Antes bloqueaba hasta terminar: con 30 carpetas el boton quedaba minutos
    colgado sin decir nada. El avance se consulta en `/api/import/progress/`.
    Los parametros van en la query; el cuerpo JSON solo cierra la puerta a
    formularios ajenos que fuercen una reimportacion entera.
    """
    if not _es_json(request):
        return _ok({"error": "se esperaba application/json"}, status=415)
    force = request.GET.get("force", "").lower() in ("1", "true", "si", "yes")
    limit = _int_param(request, "limit", 0, minimum=0, maximum=1000) or None

    job = start_import(
        settings.REPLAY_DIR,
        quiet_seconds=settings.IMPORT_QUIET_SECONDS,
        force=force,
        limit=limit,
    )
    return _ok(job.as_dict())


@require_GET
def import_progress(request: HttpRequest) -> JsonResponse:
    """Como va la importacion lanzada desde la API."""
    return _ok(import_job().as_dict())


@require_GET
def import_status(request: HttpRequest) -> JsonResponse:
    folders = find_match_folders(settings.REPLAY_DIR)
    guardadas = rondas_guardadas()
    pendientes = [f.name for f in folders if not esta_al_dia(f, guardadas)]
    # inventario, no agregado: las excluidas se listan para poder volver a contarlas
    excluidas = list(Match.objects.filter(excluded=True).order_by("-played_at"))
    etiquetas = agg.etiquetas_de_mapas({m.map_slug for m in excluidas}, incluir_excluidas=True)
    return _ok(
        {
            "replay_dir": settings.REPLAY_DIR,
            "replay_dir_exists": Path(settings.REPLAY_DIR).is_dir(),
            "folders_on_disk": len(folders),
            "folders_imported": len(folders) - len(pendientes),
            "pending": pendientes[:50],
            "excluded": [
                {
                    "id": m.pk,
                    "played_at": m.played_at.isoformat(),
                    "map": etiquetas.get((m.map_slug, m.map_id), m.map_name),
                    "score": f"{m.my_score}-{m.opponent_score}",
                }
                for m in excluidas
            ],
            "log": [_import_log_row(e) for e in ImportLog.objects.all()[:25]],
            "versions": unknowns.partidas_por_version(),
        }
    )


@require_GET
def missing_rounds(request: HttpRequest) -> JsonResponse:
    # aparte de `import_status`, que lee el disco y que la pagina espera
    return _ok({"matches": partidas_con_rondas_que_faltan()})


def _import_log_row(entry: ImportLog | None) -> dict | None:
    if not entry:
        return None
    return {
        "folder": entry.folder,
        "started_at": entry.started_at.isoformat(),
        "finished_at": entry.finished_at.isoformat() if entry.finished_at else None,
        "ok": entry.ok,
        "rounds": entry.rounds_imported,
        "message": entry.message,
    }
