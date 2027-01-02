"""Tests de clutch_vs: intentos de clutch, ganes o pierdas, y su conversion."""

from __future__ import annotations

from importlib import import_module

from django.apps import apps
from django.test import TestCase

from replays.analytics import aggregates as agg
from replays.analytics.metrics import (
    analyse_round,
    clutch_kills,
    clutch_vs,
    equipo_ganador,
    one_vx,
)
from replays.models import RoundPlayer

from .factories import ME, make_event, make_match, make_round, make_round_player

EQUIPOS = {"yo": 0, "a1": 0, "a2": 0, "r1": 1, "r2": 1, "r3": 1}


def kill(actor: str, target: str) -> dict:
    return {"kind": "Kill", "actor": actor, "target": target}


def leave(actor: str) -> dict:
    return {"kind": "PlayerLeave", "actor": actor, "target": ""}


def death(actor: str) -> dict:
    return {"kind": "Death", "actor": actor, "target": ""}


#: 5v5: el equipo 0 (A0..A4) gana la ronda
CINCO = {f"{letra}{n}": i for i, letra in enumerate("AB") for n in range(5)}

#: 2v2: "yo" y "a1" ganan la ronda
DOS = {"yo": 0, "a1": 0, "r1": 1, "r2": 1}


def con_valor(valores: dict[str, int]) -> dict[str, int]:
    return {nick: v for nick, v in valores.items() if v}


def escenario_companero_que_se_fue() -> list[dict]:
    """A0-A2 matan a B0-B2, B3 mata a A0-A2, A3 se va, A4 mata a B3 y B4."""
    return (
        [kill(f"A{n}", f"B{n}") for n in range(3)]
        + [kill("B3", f"A{n}") for n in range(3)]
        + [leave("A3"), kill("A4", "B3"), kill("A4", "B4")]
    )


class ClutchVsTests(TestCase):
    def test_quedar_solo_frente_a_tres_da_tres(self):
        valores = clutch_vs([kill("r1", "a1"), kill("r2", "a2")], EQUIPOS)
        self.assertEqual(valores["yo"], 3)
        self.assertEqual(valores["r1"], 0)

    def test_un_uno_contra_uno_le_da_uno_a_los_dos(self):
        valores = clutch_vs([kill("yo", "r1")], {"yo": 0, "r1": 1})
        self.assertEqual((valores["yo"], valores["r1"]), (1, 1))

    def test_quien_ya_estaba_solo_conserva_su_primer_valor(self):
        # r1 arranca 1v2; cae a1 y yo quedo 1v1, pero r1 sigue con su 2
        valores = clutch_vs([kill("r1", "a1")], {"yo": 0, "a1": 0, "r1": 1})
        self.assertEqual((valores["yo"], valores["r1"]), (1, 2))

    def test_el_player_leave_cuenta_como_muerte(self):
        eventos = [{"kind": "PlayerLeave", "actor": "a1", "target": ""}, kill("r1", "a2")]
        self.assertEqual(clutch_vs(eventos, EQUIPOS)["yo"], 3)

    def test_matar_despues_de_quedar_solo_no_cambia_el_valor(self):
        eventos = [kill("r1", "a1"), kill("r2", "a2"), kill("yo", "r1"), kill("yo", "r2")]
        self.assertEqual(clutch_vs(eventos, EQUIPOS)["yo"], 3)

    def test_nadie_queda_solo_da_cero_a_todos(self):
        valores = clutch_vs([kill("r1", "a1")], EQUIPOS)
        self.assertEqual(set(valores), set(EQUIPOS))
        self.assertTrue(all(v == 0 for v in valores.values()))

    def test_un_nick_desconocido_en_el_feed_se_ignora(self):
        eventos = [kill("r1", "fantasma"), {"kind": "Death", "actor": "", "target": ""},
                   kill("r1", "a1"), kill("r1", "a1"), kill("r2", "a2")]
        valores = clutch_vs(eventos, EQUIPOS)
        self.assertNotIn("fantasma", valores)
        self.assertEqual(valores["yo"], 3)

    def test_solo_desde_el_inicio_cuenta_todos_los_rivales(self):
        equipos = {"yo": 0, "r1": 1, "r2": 1, "r3": 1}
        self.assertEqual(clutch_vs([kill("yo", "r1")], equipos)["yo"], 3)

    def test_solo_desde_el_inicio_y_caer_primero_es_un_intento_perdido(self):
        equipos = {"yo": 0, "r1": 1, "r2": 1, "r3": 1}
        self.assertEqual(clutch_vs([kill("r1", "yo")], equipos)["yo"], 3)


class ClutchKillsTests(TestCase):
    def test_un_1v2_ganado_con_dos_bajas_da_2(self):
        feed = [kill("yo", "r3"), kill("r1", "a1"), kill("r2", "a2"), kill("yo", "r1"), kill("yo", "r2")]
        self.assertEqual(clutch_vs(feed, EQUIPOS)["yo"], 2)
        self.assertEqual(clutch_kills(feed, EQUIPOS)["yo"], 2)

    def test_un_1v1_ganado_por_tiempo_da_0(self):
        equipos = {"yo": 0, "a1": 0, "r1": 1}
        feed = [kill("r1", "a1")]
        self.assertEqual(clutch_vs(feed, equipos)["yo"], 1)
        self.assertEqual(clutch_kills(feed, equipos)["yo"], 0)

    def test_una_baja_antes_de_quedar_solo_no_cuenta(self):
        feed = [kill("yo", "r3"), kill("r1", "a1"), kill("r2", "a2")]
        self.assertEqual(clutch_kills(feed, EQUIPOS)["yo"], 0)

    def test_un_suicidio_despues_de_quedar_solo_no_cuenta(self):
        feed = [kill("r1", "a1"), kill("r2", "a2"), kill("yo", "yo")]
        self.assertEqual(clutch_kills(feed, EQUIPOS)["yo"], 0)

    def test_quien_arranca_solo_cuenta_desde_el_primer_evento(self):
        equipos = {"yo": 0, "r1": 1, "r2": 1}
        self.assertEqual(clutch_kills([kill("yo", "r1")], equipos)["yo"], 1)

    def test_una_baja_a_un_nick_desconocido_cuenta(self):
        feed = [kill("r1", "a1"), kill("r2", "a2"), kill("yo", "zz")]
        self.assertEqual(clutch_kills(feed, EQUIPOS)["yo"], 1)

    def test_un_autor_desconocido_no_le_suma_a_nadie(self):
        feed = [kill("r1", "a1"), kill("r2", "a2"), kill("zz", "r1")]
        valores = clutch_kills(feed, EQUIPOS)
        self.assertEqual(valores["yo"], 0)
        self.assertNotIn("zz", valores)

    def test_sin_clutch_da_cero_a_todos(self):
        valores = clutch_kills([kill("yo", "r1")], EQUIPOS)
        self.assertEqual(con_valor(valores), {})

    def test_quien_nunca_quedo_solo_da_cero_y_esta_en_el_dict(self):
        valores = clutch_kills([kill("r1", "a1"), kill("r2", "a2"), kill("yo", "r1")], EQUIPOS)
        self.assertEqual(set(valores), set(EQUIPOS))
        self.assertEqual(con_valor(valores), {"yo": 1})

    def test_un_rival_que_se_va_no_es_una_baja(self):
        feed = [kill("r1", "a1"), kill("r2", "a2"), leave("r1")]
        self.assertEqual(clutch_kills(feed, EQUIPOS)["yo"], 0)

    def test_el_atacante_que_muere_tras_quedar_solo_y_gana_da_cero(self):
        # planto, cayo y la defensa no desactivo: el clutch se gano sin bajas
        feed = [kill("r1", "a1"), kill("r2", "a2"), kill("r1", "yo")]
        self.assertEqual(clutch_vs(feed, EQUIPOS)["yo"], 3)
        self.assertEqual(clutch_kills(feed, EQUIPOS)["yo"], 0)

    def test_clutch_vs_devuelve_lo_mismo_que_antes(self):
        feed = escenario_companero_que_se_fue()
        self.assertEqual(con_valor(clutch_vs(feed, CINCO)), {"A4": 2, "B4": 1})
        self.assertEqual(con_valor(clutch_kills(feed, CINCO)), {"A4": 2})


class OneVxTests(TestCase):
    def test_un_companero_que_se_fue_no_cuenta_como_vivo(self):
        # r6-dissect da 0: A3 sigue "vivo" y A4 no queda ultimo en pie
        self.assertEqual(con_valor(one_vx(escenario_companero_que_se_fue(), CINCO, 0)), {"A4": 2})

    def test_un_rival_que_se_fue_no_suma_al_x(self):
        eventos = (
            [kill(f"A{n}", f"B{n}") for n in range(3)]
            + [kill("B3", f"A{n}") for n in range(4)]
            + [leave("B4"), kill("A4", "B3")]
        )
        # la baja a B3 llega con A4 solo; r6-dissect sumaba a B4 como vivo y daba 2
        self.assertEqual(con_valor(one_vx(eventos, CINCO, 0)), {"A4": 1})

    def test_un_muerto_que_se_desconecta_no_cambia_nada(self):
        # el abandono de A0 cae con dos en pie: si descontara otra vez, la baja
        # a B1 ya contaria para el clutch
        base = [kill("B0", f"A{n}") for n in range(3)] + [
            kill("A4", "B1"), kill("B0", "A3"), kill("A4", "B0")]
        con_abandono = [*base[:3], leave("A0"), *base[3:]]
        self.assertEqual(one_vx(con_abandono, CINCO, 0), one_vx(base, CINCO, 0))
        self.assertEqual(one_vx(base, CINCO, 0)["A4"], 4)

    def test_quien_se_fue_no_cobra_aunque_despues_figure_muerto(self):
        eventos = [kill("B0", f"A{n}") for n in range(4)] + [leave("A4"), death("A4")]
        self.assertEqual(con_valor(one_vx(eventos, CINCO, 0)), {})

    def test_si_un_companero_se_va_despues_de_la_ultima_muerte_nadie_cobra(self):
        eventos = [kill("B0", f"A{n}") for n in range(4)] + [leave("A4")]
        self.assertEqual(con_valor(one_vx(eventos, CINCO, 0)), {})

    def test_si_el_companero_se_fue_antes_el_ultimo_que_muere_cobra(self):
        eventos = (
            [leave("A4")]
            + [kill("B0", f"A{n}") for n in range(3)]
            + [kill("A3", "B1"), kill("B0", "A3")]
        )
        # la baja a B1 llega con A3 solo; B0, B2, B3 y B4 siguen en la ronda
        self.assertEqual(con_valor(one_vx(eventos, CINCO, 0)), {"A3": 5})

    def test_sin_ganador_nadie_tiene_1vx(self):
        eventos = escenario_companero_que_se_fue()
        # r6-dissect se lo da al equipo 0, que aca tendria a A4
        self.assertEqual(con_valor(one_vx(eventos, CINCO, 0)), {"A4": 2})
        self.assertEqual(one_vx(eventos, CINCO, None), dict.fromkeys(CINCO, 0))
        # con el equipo 1 como ganador el ultimo en pie es B4, frente a A4
        self.assertEqual(con_valor(one_vx(eventos, CINCO, 1)), {"B4": 1})

    def test_matar_a_tu_companero_no_suma_al_x(self):
        eventos = [kill("yo", "a1"), kill("yo", "r1"), kill("yo", "r2")]
        # antes daba 3: el teamkill llega con "yo" ya solo y sumaba como baja
        self.assertEqual(con_valor(one_vx(eventos, DOS, 0)), {"yo": 2})
        self.assertEqual(clutch_vs(eventos, DOS)["yo"], 2)

    def test_un_teamkill_con_los_rivales_muertos_no_es_un_1vx(self):
        eventos = [kill("yo", "r1"), kill("yo", "r2"), kill("yo", "a1")]
        self.assertEqual(con_valor(one_vx(eventos, DOS, 0)), {})

    def test_un_abandono_y_un_teamkill_en_la_misma_ronda(self):
        # las dos diferencias con r6-dissect juntas: a2 se va, matas a a1 y cae uno de los tres
        eventos = [leave("a2"), kill("yo", "a1"), kill("yo", "r1")]
        self.assertEqual(con_valor(one_vx(eventos, EQUIPOS, 0)), {"yo": 3})

    def test_un_suicidio_como_kill_no_suma_al_x(self):
        eventos = [kill("r1", "a1"), kill("yo", "r1"), kill("yo", "r2"), kill("yo", "yo")]
        self.assertEqual(con_valor(one_vx(eventos, DOS, 0)), {"yo": 2})

    def test_una_baja_a_un_nick_desconocido_suma_al_x(self):
        # no hay como saber de que equipo es: suma, como en `bajas_a_rivales`
        eventos = [kill("r1", "a1"), kill("yo", "nadie"), kill("yo", "r1"), kill("yo", "r2")]
        self.assertEqual(con_valor(one_vx(eventos, DOS, 0)), {"yo": 3})

    def test_el_ganador_es_el_ultimo_equipo_con_won(self):
        self.assertEqual(equipo_ganador([{"won": True}, {"won": False}]), 0)
        self.assertEqual(equipo_ganador([{"won": True}, {"won": True}]), 1)
        self.assertIsNone(equipo_ganador([{"name": "YOUR TEAM"}, {}]))
        self.assertIsNone(equipo_ganador([]))


def round_data(ganamos: bool, rivales: int) -> dict:
    """Quedo solo frente a `rivales` (el resto de mi equipo cae primero)."""
    rivales_nicks = [f"r{i}" for i in range(1, 4)]
    feed = [
        {"type": {"name": "Kill"}, "username": "r1", "target": "a1", "timeInSeconds": 120.0},
        {"type": {"name": "Kill"}, "username": "r1", "target": "a2", "timeInSeconds": 110.0},
    ]
    if rivales == 2:
        feed.insert(0, {"type": {"name": "Kill"}, "username": "yo", "target": "r3",
                        "timeInSeconds": 130.0})
    return {
        "clockStart": 180.0,
        "players": [{"username": n, "teamIndex": 0} for n in ("yo", "a1", "a2")]
        + [{"username": n, "teamIndex": 1} for n in rivales_nicks],
        "teams": [{"role": "Attack", "won": ganamos}, {"role": "Defense", "won": not ganamos}],
        "stats": [{"username": "yo", "died": not ganamos, "1vX": rivales if ganamos else 0}],
        "matchFeedback": feed,
    }


class ImportClutchTests(TestCase):
    def test_quedar_solo_frente_a_tres_y_perder_da_tres(self):
        yo = analyse_round(round_data(ganamos=False, rivales=3))["players"]["yo"]
        self.assertEqual(yo["clutch_vs"], 3)
        self.assertEqual(yo["one_vx"], 0)

    def test_quedar_solo_frente_a_dos_y_ganar_da_dos_y_el_one_vx_de_siempre(self):
        yo = analyse_round(round_data(ganamos=True, rivales=2))["players"]["yo"]
        self.assertEqual(yo["clutch_vs"], 2)
        self.assertEqual(yo["one_vx"], 2)
        self.assertTrue(yo["won"])


    def test_el_import_guarda_las_bajas_desde_que_quedo_solo(self):
        data = round_data(ganamos=True, rivales=2)
        data["matchFeedback"] += [
            {"type": {"name": "Kill"}, "username": "yo", "target": "r1", "timeInSeconds": 90.0},
            {"type": {"name": "Kill"}, "username": "yo", "target": "r2", "timeInSeconds": 80.0},
        ]
        yo = analyse_round(data)["players"]["yo"]
        self.assertEqual(yo["clutch_vs"], 2)
        # la baja a r3 fue antes de quedar solo
        self.assertEqual(yo["clutch_kills"], 2)

    def test_el_import_de_un_clutch_ganado_sin_bajas_da_cero(self):
        jugadores = analyse_round(round_data(ganamos=True, rivales=2))["players"]
        self.assertEqual(jugadores["yo"]["clutch_kills"], 0)
        self.assertEqual(jugadores["r1"]["clutch_kills"], 0)

    def test_el_import_cuenta_el_clutch_con_un_companero_que_se_fue(self):
        feed = [
            {"type": {"name": e["kind"]}, "username": e["actor"], "target": e["target"],
             "timeInSeconds": 170.0 - i}
            for i, e in enumerate(escenario_companero_que_se_fue())
        ]
        data = {
            "clockStart": 180.0,
            "players": [{"username": nick, "teamIndex": t} for nick, t in CINCO.items()],
            "teams": [{"role": "Attack", "won": True}, {"role": "Defense", "won": False}],
            # lo que da r6-dissect: A3 sigue "vivo" y nadie cobra
            "stats": [{"username": "A4", "died": False, "1vX": 0}],
            "matchFeedback": feed,
        }
        self.assertEqual(analyse_round(data)["players"]["A4"]["one_vx"], 2)


class ConversionTests(TestCase):
    def _ronda(self, indice: int, *, vs: int, won: bool, side: str = "Attack", kills_solo: int = 0):
        rnd = make_round(make_match(index=indice), 0, side=side, won=won)
        make_round_player(rnd, clutch_vs=vs, clutch_kills=kills_solo, won=won, side=side)

    def test_una_fila_por_x_con_intentos_y_ganados(self):
        self._ronda(0, vs=1, won=True)
        self._ronda(1, vs=1, won=False)
        self._ronda(2, vs=3, won=False)
        self._ronda(3, vs=0, won=True)
        filas = agg.clutch_conversion()
        self.assertEqual([f["label"] for f in filas], ["1v1", "1v3"])
        self.assertEqual((filas[0]["attempts"], filas[0]["won"], filas[0]["pct"]), (2, 1, 50.0))
        self.assertEqual((filas[1]["attempts"], filas[1]["won"], filas[1]["pct"]), (1, 0, 0.0))

    def test_el_lado_se_separa_y_filtra_con_side(self):
        self._ronda(0, vs=2, won=True, side="Attack")
        self._ronda(1, vs=2, won=False, side="Defense")
        self._ronda(2, vs=2, won=False, side="Defense")
        fila = agg.clutch_conversion()[0]
        self.assertEqual(fila["attack"], {"attempts": 1, "won": 1, "silent": 1, "pct": 100.0})
        self.assertEqual(fila["defense"], {"attempts": 2, "won": 0, "silent": 0, "pct": 0.0})
        solo_defensa = agg.clutch_conversion(side="Defense")[0]
        self.assertEqual(solo_defensa["attempts"], 2)
        self.assertIsNone(solo_defensa["attack"]["pct"])

    def test_x_de_seis_se_agrupa_en_cinco_mas(self):
        self._ronda(0, vs=5, won=False)
        self._ronda(1, vs=6, won=True)
        filas = agg.clutch_conversion()
        self.assertEqual(len(filas), 1)
        self.assertEqual((filas[0]["vs"], filas[0]["label"]), (5, "1v5+"))
        self.assertEqual((filas[0]["attempts"], filas[0]["won"]), (2, 1))

    def test_una_ronda_sin_ganador_conocido_no_cuenta_como_intento(self):
        self._ronda(0, vs=2, won=True)
        rnd = make_round(make_match(index=1), 0)
        rnd.my_team_won = None
        rnd.save(update_fields=["my_team_won"])
        make_round_player(rnd, clutch_vs=2, won=False)
        fila = agg.clutch_conversion()[0]
        self.assertEqual((fila["attempts"], fila["won"]), (1, 1))

    def test_sin_intentos_devuelve_lista_vacia(self):
        self._ronda(0, vs=0, won=True)
        self.assertEqual(agg.clutch_conversion(), [])

    def test_la_api_de_companeros_trae_la_conversion_filtrada(self):
        self._ronda(0, vs=2, won=True, side="Attack")
        self._ronda(1, vs=1, won=False, side="Defense")
        filas = self.client.get("/api/teammates/?side=Attack").json()["clutch_conversion"]
        self.assertEqual([(f["label"], f["attempts"]) for f in filas], [("1v2", 1)])


    def test_la_fila_cuenta_los_ganados_silenciosos_por_lado(self):
        self._ronda(0, vs=1, won=True, side="Attack")
        self._ronda(1, vs=1, won=True, side="Attack", kills_solo=2)
        self._ronda(2, vs=1, won=True, side="Defense")
        self._ronda(3, vs=1, won=False, side="Defense")
        fila = agg.clutch_conversion()[0]
        self.assertEqual((fila["silent"], fila["silent_pct"]), (2, 66.7))
        self.assertEqual((fila["attack"]["silent"], fila["defense"]["silent"]), (1, 1))

    def test_un_clutch_perdido_sin_bajas_no_es_silencioso(self):
        self._ronda(0, vs=2, won=False)
        fila = agg.clutch_conversion()[0]
        self.assertEqual(fila["silent"], 0)
        self.assertFalse(fila["silent_low_sample"])

    def test_cuatro_ganados_son_muestra_chica_y_cinco_no(self):
        for i in range(4):
            self._ronda(i, vs=1, won=True)
        self._ronda(10, vs=1, won=False)
        self.assertTrue(agg.clutch_conversion()[0]["silent_low_sample"])
        self._ronda(4, vs=1, won=True)
        self.assertFalse(agg.clutch_conversion()[0]["silent_low_sample"])

    def test_sin_ganados_el_pct_de_silenciosos_es_none(self):
        self._ronda(0, vs=3, won=False)
        self.assertIsNone(agg.clutch_conversion()[0]["silent_pct"])

    def test_los_silenciosos_de_las_filas_suman_lo_mismo_que_clutch_silent(self):
        self._ronda(0, vs=1, won=True, side="Attack")
        self._ronda(1, vs=2, won=True, side="Defense")
        self._ronda(2, vs=2, won=True, side="Attack", kills_solo=1)
        self._ronda(3, vs=3, won=False, side="Attack")
        rnd = make_round(make_match(index=4), 0)
        rnd.my_team_won = None
        rnd.save(update_fields=["my_team_won"])
        make_round_player(rnd, clutch_vs=1, won=False)
        for filtros in ({}, {"side": "Attack"}):
            filas = agg.clutch_conversion(**filtros)
            resumen = agg.clutch_silent(**filtros)
            self.assertEqual(sum(f["silent"] for f in filas), resumen["silent"])
            self.assertEqual(sum(f["won"] for f in filas), resumen["won"])


class ClutchSilenciosoTests(TestCase):
    def _ronda(self, indice: int, *, condicion: str, won: bool | None = True,
               side: str = "Attack", kills_solo: int = 0):
        rnd = make_round(make_match(index=indice), 0, side=side, won=bool(won))
        rnd.win_condition = condicion
        rnd.my_team_won = won
        rnd.save(update_fields=["win_condition", "my_team_won"])
        make_round_player(rnd, clutch_vs=1, clutch_kills=kills_solo, won=bool(won), side=side)

    def test_reparte_los_silenciosos_por_condicion_de_victoria(self):
        self._ronda(0, condicion="KilledOpponents")
        self._ronda(1, condicion="ObjectiveOrTime")
        self._ronda(2, condicion="ObjectiveOrTime")
        self._ronda(3, condicion="")
        self._ronda(4, condicion="KilledOpponents", kills_solo=1)
        self.assertEqual(
            agg.clutch_silent(),
            {"won": 5, "silent": 4, "silent_pct": 80.0,
             "by_condition": {"elimination": 1, "other": 2, "unknown": 1}},
        )

    def test_una_ronda_sin_ganador_no_cuenta(self):
        self._ronda(0, condicion="KilledOpponents", won=None)
        self._ronda(1, condicion="KilledOpponents", won=False)
        self.assertEqual((agg.clutch_silent()["won"], agg.clutch_silent()["silent"]), (0, 0))

    def test_respeta_el_filtro_de_lado(self):
        self._ronda(0, condicion="ObjectiveOrTime", side="Attack")
        self._ronda(1, condicion="KilledOpponents", side="Defense")
        resumen = agg.clutch_silent(side="Defense")
        self.assertEqual(resumen["silent"], 1)
        self.assertEqual(resumen["by_condition"], {"elimination": 1, "other": 0, "unknown": 0})

    def test_con_base_vacia_da_ceros(self):
        self.assertEqual(
            agg.clutch_silent(),
            {"won": 0, "silent": 0, "silent_pct": None,
             "by_condition": {"elimination": 0, "other": 0, "unknown": 0}},
        )

    def test_la_api_de_companeros_trae_clutch_silent(self):
        self._ronda(0, condicion="ObjectiveOrTime", side="Attack")
        self._ronda(1, condicion="KilledOpponents", side="Defense")
        resumen = self.client.get("/api/teammates/?side=Attack").json()["clutch_silent"]
        self.assertEqual(resumen["silent"], 1)
        self.assertEqual(resumen["by_condition"]["other"], 1)


class MigracionTests(TestCase):
    def test_la_migracion_llena_lo_ya_importado(self):
        llenar = import_module("replays.migrations.0003_roundplayer_clutch_vs").llenar
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, team_index=0)
        make_round_player(rnd, username="a1", is_me=False, team_index=0)
        for nick in ("r1", "r2"):
            make_round_player(rnd, username=nick, is_me=False, team_index=1)
        make_event(rnd, 0, "r1", "a1", clock=120.0)
        make_event(rnd, 1, "", "", kind="Death", clock=110.0)
        # ronda sin jugadores: no tiene que tumbar la migracion
        make_round(make_match(index=1), 0)

        llenar(apps, None)

        self.assertEqual(RoundPlayer.objects.get(username=ME).clutch_vs, 2)
        self.assertEqual(RoundPlayer.objects.get(username="r1").clutch_vs, 0)


class MigracionClutchKillsTests(TestCase):
    def setUp(self):
        self.llenar = import_module("replays.migrations.0005_roundplayer_clutch_kills").llenar

    def test_la_migracion_llena_clutch_kills_de_lo_ya_importado(self):
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, team_index=0, clutch_vs=2)
        make_round_player(rnd, username="a1", is_me=False, team_index=0)
        for nick in ("r1", "r2"):
            make_round_player(rnd, username=nick, is_me=False, team_index=1)
        make_event(rnd, 0, ME, "r2", clock=130.0)
        make_event(rnd, 1, "r1", "a1", clock=120.0)
        make_event(rnd, 2, ME, "r1", clock=100.0)
        # ronda sin jugadores: no tiene que tumbar la migracion
        make_round(make_match(index=1), 0)

        self.llenar(apps, None)

        # la baja a r2 fue antes de quedar solo; r1 quedo solo al caer r2 y mato a a1
        self.assertEqual(RoundPlayer.objects.get(username=ME).clutch_kills, 1)
        self.assertEqual(RoundPlayer.objects.get(username="r1").clutch_kills, 1)
        self.assertEqual(RoundPlayer.objects.get(username="a1").clutch_kills, 0)

    def test_la_migracion_no_toca_rondas_sin_intento(self):
        rnd = make_round(make_match(index=0), 0)
        jugador = make_round_player(rnd, username=ME, team_index=0, clutch_vs=0)
        make_round_player(rnd, username="r1", is_me=False, team_index=1)
        make_event(rnd, 0, ME, "r1", clock=130.0)
        RoundPlayer.objects.filter(id=jugador.id).update(clutch_kills=7)

        self.llenar(apps, None)

        self.assertEqual(RoundPlayer.objects.get(id=jugador.id).clutch_kills, 7)


class ClutchPorSitioTests(TestCase):
    def _ronda(self, indice: int, *, mapa: str, sitio: str, won: bool, side: str = "Attack"):
        rnd = make_round(make_match(index=indice, map_name=mapa), 0, side=side, site=sitio, won=won)
        make_round_player(rnd, clutch_vs=2, won=won, side=side)

    def test_clutch_por_sitio_agrupa_por_mapa_y_sitio(self):
        self._ronda(0, mapa="Border", sitio="B Armory", won=True)
        self._ronda(1, mapa="Border", sitio="B Armory", won=False)
        self._ronda(2, mapa="Border", sitio="A Ventilation", won=True)
        self._ronda(3, mapa="Bank", sitio="B Lockers", won=False)
        filas = agg.clutch_by_site()
        self.assertEqual(
            [(f["kind"], f["map"], f["site"], f["attempts"], f["won"]) for f in filas],
            [
                ("map", "Bank", None, 1, 0),
                ("site", "Bank", "B Lockers", 1, 0),
                ("map", "Border", None, 3, 2),
                ("site", "Border", "B Armory", 2, 1),
                ("site", "Border", "A Ventilation", 1, 1),
            ],
        )
        self.assertEqual(filas[3]["pct"], 50.0)
        self.assertEqual(filas[2]["slug"], "border")

    def test_una_ronda_sin_sitio_va_a_sin_sitio(self):
        self._ronda(0, mapa="Border", sitio="", won=True)
        self._ronda(1, mapa="Border", sitio="", won=False)
        self._ronda(2, mapa="Border", sitio="B Armory", won=True)
        filas = agg.clutch_by_site()
        self.assertEqual([f["site"] for f in filas], [None, "B Armory", "Sin sitio"])
        self.assertEqual(filas[0]["attempts"], 3)
        self.assertEqual(filas[2]["attempts"], 2)

    def test_cuatro_intentos_son_muestra_chica_y_cinco_no(self):
        for i in range(5):
            self._ronda(i, mapa="Border", sitio="B Armory", won=i % 2 == 0)
        for i in range(5, 9):
            self._ronda(i, mapa="Border", sitio="A Ventilation", won=True)
        total, armory, ventilation = agg.clutch_by_site()
        self.assertEqual(agg.CLUTCH_SITIO_MIN, 5)
        self.assertEqual((armory["site"], armory["attempts"], armory["low_sample"]), ("B Armory", 5, False))
        self.assertEqual(
            (ventilation["site"], ventilation["attempts"], ventilation["low_sample"]), ("A Ventilation", 4, True)
        )
        self.assertFalse(total["low_sample"])

    def test_una_ronda_sin_ganador_no_cuenta_como_intento_por_sitio(self):
        self._ronda(0, mapa="Border", sitio="B Armory", won=True)
        rnd = make_round(make_match(index=1, map_name="Border"), 0, site="B Armory")
        rnd.my_team_won = None
        rnd.save(update_fields=["my_team_won"])
        make_round_player(rnd, clutch_vs=2, won=False)
        total, sitio = agg.clutch_by_site()
        self.assertEqual((total["attempts"], sitio["attempts"], sitio["won"]), (1, 1, 1))

    def test_clutch_por_sitio_respeta_el_filtro_de_lado(self):
        self._ronda(0, mapa="Border", sitio="B Armory", won=True, side="Attack")
        self._ronda(1, mapa="Border", sitio="B Armory", won=False, side="Defense")
        self._ronda(2, mapa="Bank", sitio="B Lockers", won=False, side="Defense")
        filas = self.client.get("/api/teammates/?side=Attack").json()["clutch_by_site"]
        self.assertEqual([(f["map"], f["site"], f["attempts"]) for f in filas], [("Border", None, 1), ("Border", "B Armory", 1)])

    def test_clutch_por_sitio_con_base_vacia_es_lista_vacia(self):
        self.assertEqual(agg.clutch_by_site(), [])
        respuesta = self.client.get("/api/teammates/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["clutch_by_site"], [])


class ClutchPorOperadorTests(TestCase):
    def _ronda(self, indice: int, *, operator: str, won: bool, side: str = "Attack"):
        rnd = make_round(make_match(index=indice), 0, side=side, won=won)
        make_round_player(rnd, clutch_vs=2, won=won, side=side, operator=operator)

    def test_una_fila_por_operador_y_lado_con_intentos_y_ganados(self):
        self._ronda(0, operator="Ash", won=True)
        self._ronda(1, operator="Ash", won=False)
        self._ronda(2, operator="Ash", won=True)
        self._ronda(3, operator="Mute", won=True, side="Defense")
        self._ronda(4, operator="Thermite", won=False)
        filas = agg.clutch_by_operator()
        self.assertEqual(
            [(f["operator"], f["side"], f["attempts"], f["won"]) for f in filas],
            [("Ash", "Attack", 3, 2), ("Mute", "Defense", 1, 1), ("Thermite", "Attack", 1, 0)],
        )
        self.assertEqual(filas[0]["pct"], 66.7)
        self.assertEqual(filas[2]["pct"], 0.0)

    def test_los_intentos_suman_lo_mismo_que_la_conversion_menos_sin_operador(self):
        self._ronda(0, operator="Ash", won=True)
        self._ronda(1, operator="Mute", won=False, side="Defense")
        self._ronda(2, operator="", won=True)
        por_operador = sum(f["attempts"] for f in agg.clutch_by_operator())
        conversion = sum(f["attempts"] for f in agg.clutch_conversion())
        self.assertEqual(conversion, 3)
        self.assertEqual(por_operador, conversion - 1)
        self.assertNotIn("", [f["operator"] for f in agg.clutch_by_operator()])

    def test_cuatro_intentos_son_muestra_chica_y_cinco_no(self):
        minimo = agg.CLUTCH_OPERADOR_MIN
        for i in range(minimo):
            self._ronda(i, operator="Ash", won=i % 2 == 0)
        for i in range(minimo, 2 * minimo - 1):
            self._ronda(i, operator="Thermite", won=True)
        ash, thermite = agg.clutch_by_operator()
        self.assertEqual((ash["operator"], ash["attempts"], ash["low_sample"]), ("Ash", minimo, False))
        self.assertEqual((thermite["operator"], thermite["attempts"], thermite["low_sample"]), ("Thermite", minimo - 1, True))

    def test_una_ronda_sin_ganador_no_cuenta_como_intento_por_operador(self):
        self._ronda(0, operator="Ash", won=True)
        rnd = make_round(make_match(index=1), 0, side="Attack")
        rnd.my_team_won = None
        rnd.save(update_fields=["my_team_won"])
        make_round_player(rnd, clutch_vs=2, won=False, side="Attack", operator="Ash")
        (fila,) = agg.clutch_by_operator()
        self.assertEqual((fila["attempts"], fila["won"]), (1, 1))

    def test_una_fila_sin_lado_no_sale_por_operador(self):
        # sin el descarte saldria una fila con lado vacio que el CSV escribe como Defensa
        self._ronda(0, operator="Ash", won=True)
        self._ronda(1, operator="Thermite", won=True)
        RoundPlayer.objects.filter(operator="Thermite").update(side="")
        self.assertEqual([f["operator"] for f in agg.clutch_by_operator()], ["Ash"])

    def test_clutch_por_operador_respeta_el_filtro_de_lado(self):
        self._ronda(0, operator="Ash", won=True, side="Attack")
        self._ronda(1, operator="Mute", won=False, side="Defense")
        self._ronda(2, operator="Jager", won=True, side="Defense")
        filas = self.client.get("/api/teammates/?side=Attack").json()["clutch_by_operator"]
        self.assertEqual([(f["operator"], f["side"], f["attempts"]) for f in filas], [("Ash", "Attack", 1)])

    def test_la_api_de_companeros_trae_clutch_por_operador_vacio_sin_datos(self):
        self.assertEqual(agg.clutch_by_operator(), [])
        respuesta = self.client.get("/api/teammates/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["clutch_by_operator"], [])
