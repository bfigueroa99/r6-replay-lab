"""Rivales que te ganan el 1vX: el ultimo vivo del otro equipo y cuantas rondas gana igual."""

from __future__ import annotations

from django.test import TestCase

from replays.analytics import aggregates as agg

from .factories import make_match, make_round, make_round_player

_indice = iter(range(10_000))


def ronda(rivales: dict[str, int] | None = None, *, gana_el_rival: bool | None = True,
          side: str = "Attack", mapa: str = "Club House", mi_equipo: int = 0,
          companeros: dict[str, int] | None = None, mi_clutch: int = 0, excluida: bool = False):
    """Una ronda en una partida nueva; `rivales` y `companeros` son nick -> `clutch_vs`."""
    rnd = make_round(
        make_match(index=next(_indice), map_name=mapa, excluded=excluida),
        1, side=side, won=not gana_el_rival,
    )
    make_round_player(rnd, team_index=mi_equipo, clutch_vs=mi_clutch)
    for nick, vs in (companeros or {}).items():
        make_round_player(rnd, username=nick, is_me=False, team_index=mi_equipo, clutch_vs=vs)
    otro_lado = "Defense" if side == "Attack" else "Attack"
    filas = {
        nick: make_round_player(rnd, username=nick, is_me=False, team_index=1 - mi_equipo,
                                clutch_vs=vs, side=otro_lado, won=bool(gana_el_rival))
        for nick, vs in (rivales or {}).items()
    }
    if gana_el_rival is None:
        # al final: `RoundPlayer.won` no admite nulo y sale de la ronda
        rnd.my_team_won = None
        rnd.save()
    return filas


def cuenta(fila: dict) -> tuple:
    return fila["attempts"], fila["escaped"], fila["pct"]


class RivalesQueTeGananEl1vXTests(TestCase):
    def test_uno_que_ganas_y_uno_que_se_escapa(self):
        ronda({"Rival": 1, "Otro": 0}, gana_el_rival=True)
        ronda({"Rival": 1}, gana_el_rival=False)
        ronda({"Rival": 0}, gana_el_rival=True)
        data = agg.rival_clutches()
        self.assertEqual(cuenta(data["total"]), (2, 1, 50.0))
        self.assertEqual([(f["username"], *cuenta(f)) for f in data["rivals"]], [("Rival", 2, 1, 50.0)])

    def test_tramos_suman_el_total(self):
        for vs, gana in ((1, True), (1, True), (1, False), (2, True), (3, False), (5, True)):
            ronda({"Rival": vs}, gana_el_rival=gana)
        data = agg.rival_clutches()
        self.assertEqual(
            [(f["vs"], f["label"], *cuenta(f)) for f in data["by_vs"]],
            [(1, "1v1", 3, 2, 66.7), (2, "1v2", 1, 1, 100.0), (3, "1v3+", 2, 1, 50.0)],
        )
        self.assertEqual(cuenta(data["total"]), (6, 4, 66.7))

    def test_un_tramo_sin_intentos_no_sale(self):
        ronda({"Rival": 2})
        self.assertEqual([f["label"] for f in agg.rival_clutches()["by_vs"]], ["1v2"])

    def test_sin_ganador_no_es_intento(self):
        ronda({"Rival": 2}, gana_el_rival=None)
        self.assertEqual(agg.rival_clutches()["total"]["attempts"], 0)

    def test_el_equipo_se_lee_en_cada_ronda(self):
        # Seba juega contigo en una y contra ti en las otras dos: solo suman esas
        ronda({}, companeros={"Seba": 1})
        ronda({"Seba": 1})
        # aqui tu fila es la del equipo 1
        ronda({"Seba": 2}, mi_equipo=1, gana_el_rival=False)
        data = agg.rival_clutches()
        self.assertEqual([(f["username"], *cuenta(f)) for f in data["rivals"]], [("Seba", 2, 1, 50.0)])
        self.assertEqual(data["total"]["attempts"], 2)

    def test_tus_clutches_y_los_de_tu_equipo_no_entran(self):
        ronda({"Rival": 0}, mi_clutch=2)
        ronda({"Rival": 0}, companeros={"Seba": 3})
        ronda({"Rival": 0}, companeros={"Seba": 3}, mi_equipo=1)
        self.assertEqual(agg.rival_clutches()["total"]["attempts"], 0)

    def test_un_1v1_se_ve_de_los_dos_lados(self):
        ronda({"Rival": 1}, mi_clutch=1, gana_el_rival=True)
        self.assertEqual(cuenta(agg.rival_clutches()["total"]), (1, 1, 100.0))
        propia = agg.clutch_conversion()[0]
        self.assertEqual((propia["attempts"], propia["won"]), (1, 0))

    def test_un_cambio_de_nick_no_parte_la_fila(self):
        ronda({"Rival": 1})
        fila = ronda({"Rival": 2}, gana_el_rival=False)["Rival"]
        fila.username = "RivalNuevo"
        fila.save()
        data = agg.rival_clutches()
        self.assertEqual([(f["player_id"], *cuenta(f)) for f in data["rivals"]],
                         [(fila.player_id, 2, 1, 50.0)])

    def test_un_solo_intento_no_se_lista_y_se_cuenta(self):
        ronda({"Una": 1})
        ronda({"Otra": 2})
        ronda({"Dos": 1})
        ronda({"Dos": 1})
        data = agg.rival_clutches()
        self.assertEqual([f["username"] for f in data["rivals"]], ["Dos"])
        self.assertEqual(data["single_attempt"], 2)
        self.assertEqual(data["total"]["attempts"], 4)

    def test_orden_por_intentos_escapados_y_nick(self):
        for nick, ganadas, perdidas in (("Zeta", 1, 1), ("Alfa", 1, 1), ("Mas", 2, 0), ("Tres", 0, 3)):
            for gana in [True] * ganadas + [False] * perdidas:
                ronda({nick: 1}, gana_el_rival=gana)
        self.assertEqual([f["username"] for f in agg.rival_clutches()["rivals"]],
                         ["Tres", "Mas", "Alfa", "Zeta"])

    def test_4_avisan_y_5_no(self):
        for _ in range(agg.CLUTCH_RIVAL_MIN - 1):
            ronda({"Rival": 1})
        data = agg.rival_clutches()
        self.assertTrue(all(f["low_sample"] for f in (data["total"], *data["by_vs"], *data["rivals"])))
        ronda({"Rival": 1})
        data = agg.rival_clutches()
        self.assertFalse(any(f["low_sample"] for f in (data["total"], *data["by_vs"], *data["rivals"])))

    def test_filtro_de_lado_y_de_mapa(self):
        # el lado es el tuyo: atacas y el rival que queda solo defiende
        ronda({"Rival": 1}, side="Attack", mapa="Border")
        ronda({"Rival": 1}, side="Defense", mapa="Club House", gana_el_rival=False)
        self.assertEqual(cuenta(agg.rival_clutches(side="Attack")["total"]), (1, 1, 100.0))
        self.assertEqual(cuenta(agg.rival_clutches(map="club-house")["total"]), (1, 0, 0.0))

    def test_una_excluida_no_cuenta(self):
        ronda({"Rival": 1}, excluida=True)
        self.assertEqual(agg.rival_clutches()["total"]["attempts"], 0)

    def test_sin_intentos(self):
        self.assertEqual(self.client.get("/api/duels/rival-clutches/").json(), {
            "min_attempts": 5,
            "total": {"attempts": 0, "escaped": 0, "pct": None, "low_sample": True},
            "by_vs": [],
            "rivals": [],
            "single_attempt": 0,
        })

    def test_consultas_constantes(self):
        ronda({"Rival": 1})
        with self.assertNumQueries(1):
            agg.rival_clutches()
        for i in range(5):
            ronda({f"Rival{i}": 2, "Rival": 0})
        with self.assertNumQueries(1):
            agg.rival_clutches()
