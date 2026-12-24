"""Tests de la ventana de trade configurable y del recalculo."""

from __future__ import annotations

from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from pydissect.constants import Y9S4
from replays.analytics.metrics import analyse_round, trade_window
from replays.models import Event, Match, RoundPlayer
from replays.recompute import recompute

from .factories import ME, make_event, make_match, make_round, make_round_player


def round_data(gap: float) -> dict:
    """Una ronda donde el trade llega `gap` segundos despues de la muerte."""
    return {
        "clockStart": 180.0,
        "players": [
            {"username": "yo", "teamIndex": 0},
            {"username": "amigo", "teamIndex": 0},
            {"username": "rival", "teamIndex": 1},
        ],
        "teams": [{"role": "Attack"}, {"role": "Defense"}],
        "stats": [
            {"username": "yo", "kills": 0, "died": True},
            {"username": "amigo", "kills": 1, "died": False},
            {"username": "rival", "kills": 1, "died": True},
        ],
        "matchFeedback": [
            {"type": {"name": "Kill"}, "username": "rival", "target": "yo", "timeInSeconds": 100.0},
            {
                "type": {"name": "Kill"},
                "username": "amigo",
                "target": "rival",
                "timeInSeconds": 100.0 - gap,
            },
        ],
    }


class VentanaTests(TestCase):
    def test_la_ventana_sale_de_settings(self):
        self.assertEqual(trade_window(), 3.0)
        with self.settings(TRADE_WINDOW_SECONDS=10):
            self.assertEqual(trade_window(), 10.0)

    def test_con_ventana_corta_la_venganza_tardia_no_cuenta(self):
        analisis = analyse_round(round_data(gap=6.0), window=3.0)
        self.assertFalse(analisis["players"]["yo"]["was_traded"])
        self.assertTrue(analisis["players"]["yo"]["untraded_death"])
        self.assertEqual(analisis["players"]["amigo"]["trade_kills"], 0)

    def test_con_ventana_larga_la_misma_venganza_si_cuenta(self):
        analisis = analyse_round(round_data(gap=6.0), window=10.0)
        self.assertTrue(analisis["players"]["yo"]["was_traded"])
        self.assertFalse(analisis["players"]["yo"]["untraded_death"])
        self.assertEqual(analisis["players"]["amigo"]["trade_kills"], 1)

    def test_sin_argumento_usa_la_de_settings(self):
        with self.settings(TRADE_WINDOW_SECONDS=10):
            analisis = analyse_round(round_data(gap=6.0))
        self.assertTrue(analisis["players"]["yo"]["was_traded"])

    def test_el_kst_sigue_a_la_ventana(self):
        """Morir sin aportar deja de contar si la muerte se vengo."""
        self.assertFalse(analyse_round(round_data(gap=6.0), window=3.0)["players"]["yo"]["kst"])
        self.assertTrue(analyse_round(round_data(gap=6.0), window=10.0)["players"]["yo"]["kst"])


class RecomputeTests(TestCase):
    def setUp(self):
        match = make_match(index=0)
        self.rnd = make_round(match, 0)
        make_round_player(self.rnd, username=ME, kills=0, died=True, was_traded=False)
        make_round_player(self.rnd, username="amigo", is_me=False, team_index=0, kills=1, died=False)
        make_round_player(self.rnd, username="rival", is_me=False, team_index=1, kills=1, died=True)
        # el rival me mata y mi amigo lo venga 6 segundos despues
        make_event(self.rnd, 0, "rival", ME, clock=100.0)
        make_event(self.rnd, 1, "amigo", "rival", clock=94.0)

    def _yo(self) -> RoundPlayer:
        return RoundPlayer.objects.get(username=ME)

    def test_con_ventana_larga_aparece_el_trade(self):
        result = recompute(window=10.0)
        self.assertEqual(result.rounds, 1)
        self.assertTrue(result.changed)

        yo = self._yo()
        self.assertTrue(yo.was_traded)
        self.assertFalse(yo.untraded_death)
        self.assertTrue(yo.kst)
        self.assertEqual(RoundPlayer.objects.get(username="amigo").trade_kills, 1)
        self.assertTrue(Event.objects.get(order=0).traded)

    def test_volver_atras_saca_el_trade(self):
        """Achicar la ventana tiene que poder **quitar** trades, no solo sumar."""
        recompute(window=10.0)
        recompute(window=3.0)

        yo = self._yo()
        self.assertFalse(yo.was_traded)
        self.assertTrue(yo.untraded_death)
        self.assertEqual(RoundPlayer.objects.get(username="amigo").trade_kills, 0)
        self.assertFalse(Event.objects.get(order=0).traded)

    def test_es_idempotente(self):
        self.assertTrue(recompute(window=10.0).changed)
        self.assertFalse(recompute(window=10.0).changed)

    def test_dry_run_no_escribe(self):
        result = recompute(window=10.0, dry_run=True)
        self.assertTrue(result.changed)
        self.assertFalse(self._yo().was_traded)

    def test_no_toca_lo_que_no_depende_de_la_ventana(self):
        antes = self._yo()
        kills, died, operator = antes.kills, antes.died, antes.operator
        recompute(window=10.0)
        despues = self._yo()
        self.assertEqual((despues.kills, despues.died, despues.operator), (kills, died, operator))

    def test_una_ronda_sin_jugadores_no_revienta(self):
        make_round(make_match(index=1), 0)
        self.assertEqual(recompute(window=3.0).rounds, 2)


class RecomputeDobleTests(TestCase):
    def setUp(self):
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, kills=0, died=True)
        make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=0, died=True)
        # como lo dejaba el import viejo: una baja vengadora contada dos veces
        make_round_player(rnd, username="vengador", is_me=False, team_index=0, kills=1, died=False,
                          trade_kills=2)
        make_round_player(rnd, username="rival", is_me=False, team_index=1, kills=2, died=True)
        make_event(rnd, 0, "rival", ME, clock=100.0)
        make_event(rnd, 1, "rival", "amigo", clock=99.0)
        make_event(rnd, 2, "vengador", "rival", clock=98.0)

    def test_recompute_corrige_el_trade_kill_contado_doble(self):
        result = recompute(window=3.0)
        self.assertEqual(RoundPlayer.objects.get(username="vengador").trade_kills, 1)
        self.assertGreaterEqual(result.players_changed, 1)
        self.assertTrue(result.changed)
        self.assertFalse(recompute(window=3.0).changed)


class ComandoTests(TestCase):
    def setUp(self):
        match = make_match(index=0)
        rnd = make_round(match, 0)
        make_round_player(rnd, username=ME, kills=0, died=True)
        # como lo deja el import de hoy: el rival arranca solo frente a dos y tras
        # mi muerte quedan 1v1, con clutch_vs ya calculado
        # y el 1vX: muero yo, queda 1v1 y el amigo mata al rival
        amigo = make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=1,
                                  died=False, clutch_vs=1, clutch_kills=1, one_vx=1)
        make_round_player(rnd, username="rival", is_me=False, team_index=1, kills=1, died=True,
                          clutch_vs=2, clutch_kills=1)
        make_event(rnd, 0, "rival", ME, clock=100.0)
        make_event(rnd, 1, "amigo", "rival", clock=94.0)
        # y quien te venga (ficha 109): vivo cuando cai, su baja llega fuera de la ventana
        amigo.alive_not_avenged_me = True
        amigo.save(update_fields=["alive_not_avenged_me"])

    def _correr(self, *args) -> str:
        out = StringIO()
        call_command("recompute", *args, stdout=out)
        return out.getvalue()

    def test_sin_cambios_lo_dice(self):
        self.assertIn("Nada que recalcular", self._correr())

    def test_reporta_el_cambio(self):
        salida = self._correr("--window", "10")
        self.assertIn("ventana de 10s", salida)
        self.assertIn("filas de jugador", salida)

    def test_dry_run_avisa_y_no_toca(self):
        self.assertIn("[dry-run]", self._correr("--dry-run", "--window", "10"))
        self.assertFalse(RoundPlayer.objects.get(username=ME).was_traded)

    def test_ventana_invalida(self):
        err = StringIO()
        call_command("recompute", "--window", "0", stderr=err)
        self.assertIn("mayor que cero", err.getvalue())


class RecomputeClutchTests(TestCase):
    def setUp(self):
        rnd = make_round(make_match(index=0), 0)
        # importada antes de la columna: clutch_vs quedo en 0
        make_round_player(rnd, username=ME, kills=0, died=True, team_index=0)
        for nick in ("a1", "a2"):
            make_round_player(rnd, username=nick, is_me=False, team_index=0, kills=0, died=True)
        for nick in ("r1", "r2", "r3"):
            make_round_player(rnd, username=nick, is_me=False, team_index=1, kills=0, died=False)
        make_event(rnd, 0, "r1", "a1", clock=120.0)
        make_event(rnd, 1, "r2", "a2", clock=110.0)

    def test_recompute_llena_clutch_vs_de_una_partida_vieja(self):
        self.assertTrue(recompute(window=3.0).changed)
        self.assertEqual(RoundPlayer.objects.get(username=ME).clutch_vs, 3)
        self.assertEqual(RoundPlayer.objects.get(username="r1").clutch_vs, 0)

    def test_dry_run_no_escribe_clutch_vs(self):
        self.assertTrue(recompute(window=3.0, dry_run=True).changed)
        self.assertEqual(RoundPlayer.objects.get(username=ME).clutch_vs, 0)


class RecomputeClutchKillsTests(TestCase):
    """Importada antes de la columna: clutch_kills quedo en 0 aunque peleo el clutch."""

    def setUp(self):
        rnd = make_round(make_match(index=0), 0)
        make_round_player(rnd, username=ME, kills=2, died=False, team_index=0)
        make_round_player(rnd, username="a1", is_me=False, team_index=0, kills=0, died=True)
        for nick in ("r1", "r2"):
            make_round_player(rnd, username=nick, is_me=False, team_index=1, kills=0, died=True)
        make_event(rnd, 0, "r1", "a1", clock=120.0)
        make_event(rnd, 1, ME, "r1", clock=110.0)
        make_event(rnd, 2, ME, "r2", clock=100.0)
        # el resto ya al dia: solo falta clutch_kills
        recompute(window=3.0)
        RoundPlayer.objects.filter(username=ME).update(clutch_kills=0)

    def test_recompute_llena_clutch_kills_de_una_partida_vieja(self):
        self.assertEqual(recompute(window=3.0).players_changed, 1)
        yo = RoundPlayer.objects.get(username=ME)
        self.assertEqual((yo.clutch_vs, yo.clutch_kills), (2, 2))

    def test_dry_run_no_escribe_clutch_kills(self):
        self.assertEqual(recompute(window=3.0, dry_run=True).players_changed, 1)
        self.assertEqual(RoundPlayer.objects.get(username=ME).clutch_kills, 0)

    def test_recompute_de_clutch_kills_es_idempotente(self):
        recompute(window=3.0)
        self.assertFalse(recompute(window=3.0).changed)
        self.assertEqual(RoundPlayer.objects.get(username=ME).clutch_kills, 2)

    def test_recompute_con_un_jugador_que_nunca_quedo_solo_no_revienta(self):
        # a1 nunca quedo solo (cae primero) y tiene que estar en el calculo; r2 quedo
        # solo al caer r1 pero no mato a nadie
        recompute(window=3.0)
        self.assertEqual(RoundPlayer.objects.get(username="a1").clutch_kills, 0)
        self.assertEqual(RoundPlayer.objects.get(username="r2").clutch_kills, 0)


class RecomputeOneVxTests(TestCase):
    """Importada antes de la ficha 69: A3 se fue y A4 quedo con 1vX 0."""

    def setUp(self):
        rnd = make_round(make_match(index=0), 0)
        # como lo guarda el import; las factories no ponen `won`
        rnd.teams = [{"name": "YOUR TEAM", "won": True}, {"name": "ENEMY TEAM", "won": False}]
        rnd.save(update_fields=["teams"])
        for n in range(5):
            make_round_player(rnd, username=f"A{n}", is_me=n == 0, team_index=0,
                              kills=0, died=n < 3)
            make_round_player(rnd, username=f"B{n}", is_me=False, team_index=1,
                              kills=0, died=True)
        eventos = (
            [(f"A{n}", f"B{n}", "Kill") for n in range(3)]
            + [("B3", f"A{n}", "Kill") for n in range(3)]
            + [("A3", "", "PlayerLeave"), ("A4", "B3", "Kill"), ("A4", "B4", "Kill")]
        )
        for orden, (actor, target, kind) in enumerate(eventos):
            make_event(rnd, orden, actor, target, kind=kind, clock=170.0 - orden)
        # el resto (bajas, trades, clutch_vs) ya al dia: solo cambia el 1vX
        recompute(window=3.0)
        RoundPlayer.objects.filter(username="A4").update(one_vx=0)

    def test_recompute_cuenta_el_clutch_con_un_companero_que_se_fue(self):
        self.assertEqual(recompute(window=3.0).players_changed, 1)
        self.assertEqual(RoundPlayer.objects.get(username="A4").one_vx, 2)

    def test_recompute_dry_run_cuenta_el_1vx_sin_escribir(self):
        self.assertEqual(recompute(window=3.0, dry_run=True).players_changed, 1)
        self.assertEqual(RoundPlayer.objects.get(username="A4").one_vx, 0)

    def test_recompute_de_1vx_es_idempotente(self):
        recompute(window=3.0)
        self.assertFalse(recompute(window=3.0).changed)
        self.assertEqual(RoundPlayer.objects.get(username="A4").one_vx, 2)


class RecomputeOneVxTeamkillTests(TestCase):
    """Importada antes de la ficha 171: el teamkill del final quedo como un 1v1."""

    def setUp(self):
        rnd = make_round(make_match(index=0), 0)
        # como lo guarda el import; las factories no ponen `won`
        rnd.teams = [{"name": "YOUR TEAM", "won": True}, {"name": "ENEMY TEAM", "won": False}]
        rnd.save(update_fields=["teams"])
        make_round_player(rnd, username=ME, kills=2, died=False)
        make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=0, died=True)
        for nick in ("r1", "r2"):
            make_round_player(rnd, username=nick, is_me=False, team_index=1, kills=0, died=True)
        for orden, victima in enumerate(("r1", "r2", "amigo")):
            make_event(rnd, orden, ME, victima, clock=150.0 - 10 * orden)
        # el resto ya al dia: solo cambia el 1vX
        recompute(window=3.0)
        RoundPlayer.objects.filter(username=ME).update(one_vx=1)

    def test_recompute_saca_el_1vx_de_un_teamkill(self):
        self.assertEqual(recompute(window=3.0).players_changed, 1)
        self.assertEqual(RoundPlayer.objects.get(username=ME).one_vx, 0)
        self.assertFalse(recompute(window=3.0).changed)


class RecomputeBajasTests(TestCase):
    """Lo importado antes de la ficha 67 cuenta los teamkills como bajas."""

    def setUp(self):
        self.match = make_match(index=0)
        rnd = make_round(self.match, 0)
        make_round_player(rnd, username=ME, kills=3, headshots=1, died=False)
        make_round_player(rnd, username="amigo", is_me=False, team_index=0, kills=0, died=True)
        for nick in ("r1", "r2"):
            make_round_player(rnd, username=nick, is_me=False, team_index=1, kills=0, died=True)
        make_event(rnd, 0, ME, "r1", clock=150.0)
        make_event(rnd, 1, ME, "amigo", clock=140.0, headshot=True)
        make_event(rnd, 2, ME, "r2", clock=130.0)

    def _yo(self) -> RoundPlayer:
        return RoundPlayer.objects.get(username=ME)

    def test_recompute_saca_los_teamkills_de_las_bajas(self):
        result = recompute(window=3.0)
        self.assertGreaterEqual(result.players_changed, 1)
        yo = self._yo()
        self.assertEqual((yo.kills, yo.headshots), (2, 0))

    def test_recompute_dry_run_cuenta_las_bajas_sin_escribir(self):
        result = recompute(window=3.0, dry_run=True)
        self.assertGreaterEqual(result.players_changed, 1)
        self.assertEqual(self._yo().kills, 3)

    def test_recompute_de_bajas_es_idempotente(self):
        recompute(window=3.0)
        self.assertEqual(recompute(window=3.0).players_changed, 0)

    def test_overview_y_scoreboard_cuentan_dos_bajas_con_un_teamkill(self):
        recompute(window=3.0)
        overall = self.client.get("/api/overview/").json()["overall"]
        self.assertEqual(overall["kills"], 2)
        self.assertEqual((overall["k2"], overall["k3"]), (1, 0))

        # tus numeros jugando con el compañero al que mataste
        amigo = RoundPlayer.objects.get(username="amigo").player_id
        self.assertEqual(self.client.get(f"/api/players/{amigo}/").json()["with"]["kills"], 2)

        fila = next(f for f in self.client.get(f"/api/matches/{self.match.id}/").json()["scoreboard"]
                    if f["username"] == ME)
        self.assertEqual((fila["kills"], fila["k2"], fila["k3"]), (2, 1, 0))


class ApiTests(TestCase):
    def test_la_ventana_se_ve_en_la_api(self):
        self.assertEqual(self.client.get("/api/health/").json()["trade_window"], 3.0)
        self.assertEqual(
            self.client.get("/api/overview/").json()["data_health"]["trade_window"], 3.0
        )


class ResultadoDePartidaTests(TestCase):
    """`recompute` rehace `Match.won` con la regla del tipo de partida."""

    def setUp(self):
        # importadas antes del arreglo: gano el que tenia mas rondas
        self.ranked = make_match(index=0, my_score=3, opponent_score=2)
        self.unranked = make_match(index=1, my_score=3, opponent_score=2, match_type="Unranked")
        self.cerrada = make_match(index=2, my_score=4, opponent_score=2)

    def test_recompute_deja_sin_resultado_la_ranked_que_no_cierra(self):
        result = recompute()
        self.assertEqual(result.matches_changed, 1)
        self.assertIsNone(Match.objects.get(pk=self.ranked.pk).won)
        self.assertIs(Match.objects.get(pk=self.unranked.pk).won, True)
        self.assertIs(Match.objects.get(pk=self.cerrada.pk).won, True)

    def test_recompute_dry_run_cuenta_las_partidas_sin_escribir(self):
        result = recompute(dry_run=True)
        self.assertEqual(result.matches_changed, 1)
        self.assertTrue(result.changed)
        self.assertIs(Match.objects.get(pk=self.ranked.pk).won, True)

    def test_recompute_no_toca_una_ranked_anterior_a_y9s4(self):
        # sin marcador por ronda no hay regla: sigue ganando el que tiene mas rondas
        vieja = make_match(index=3, my_score=3, opponent_score=2, code_version=Y9S4 - 1)
        recompute()
        self.assertIs(Match.objects.get(pk=vieja.pk).won, True)

    def test_recompute_de_resultados_es_idempotente(self):
        recompute()
        result = recompute()
        self.assertEqual(result.matches_changed, 0)
        self.assertFalse(result.changed)

    def test_el_comando_cuenta_las_partidas_que_cambian(self):
        salida = StringIO()
        call_command("recompute", "--dry-run", stdout=salida)
        self.assertIn("1 partidas (resultado)", salida.getvalue())
        salida = StringIO()
        call_command("recompute", stdout=salida)
        call_command("recompute", stdout=salida)
        self.assertIn("Nada que recalcular", salida.getvalue())
