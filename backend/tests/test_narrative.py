"""Tests del resumen narrativo por ronda.

El resumen es texto derivado: lo que importa es que no afirme nada que los
eventos no digan, y que se calle cuando no hay dato.
"""

from __future__ import annotations

from django.test import TestCase, override_settings

from replays.analytics.narrative import describe_round


def jugador(username, *, equipo=0, yo=False, **extra):
    base = {
        "username": username,
        "team_index": equipo,
        "is_me": yo,
        "kills": 0,
        "died": False,
        "survived": True,
        "trade_kills": 0,
        "one_vx": 0,
        "untraded_death": False,
        "death_elapsed": None,
    }
    base.update(extra)
    return base


def baja(actor, target, *, clock, elapsed, traded=False, kind="Kill"):
    return {
        "kind": kind,
        "actor": actor,
        "target": target,
        "clock": clock,
        "elapsed": elapsed,
        "traded": traded,
    }


def ronda(players, events, **extra):
    base = {
        "clock_start": 180.0,
        "clock_end": 20.0,
        "duration": 160.0,
        "win_condition": "KilledOpponents",
        "win_condition_certain": True,
        "possible_plant": False,
        "players": players,
        "events": events,
    }
    base.update(extra)
    return base


YO = "BearF99"


class AperturaTests(TestCase):
    def test_perder_el_primer_duelo_propio(self):
        r = ronda(
            [jugador(YO, yo=True, died=True, survived=False, untraded_death=True, death_elapsed=20.0),
             jugador("rival", equipo=1)],
            [baja("rival", YO, clock=160.0, elapsed=20.0)],
        )
        frases = describe_round(r)
        self.assertIn("perdiste el primer duelo: te mató rival", frases[0])
        self.assertIn("Nadie la vengó", frases[0])

    def test_ganar_el_primer_duelo_lo_dice_del_otro_lado(self):
        """Que el rival no vengue su muerte es una ventaja, no un reproche."""
        r = ronda(
            [jugador(YO, yo=True, kills=1), jugador("rival", equipo=1, died=True, survived=False)],
            [baja(YO, "rival", clock=160.0, elapsed=20.0)],
        )
        self.assertIn("El rival no la vengó", describe_round(r)[0])

    def test_el_trade_trae_el_margen(self):
        r = ronda(
            [jugador(YO, yo=True, died=True, survived=False, death_elapsed=20.0),
             jugador("amigo"), jugador("rival", equipo=1)],
            [
                baja("rival", YO, clock=160.0, elapsed=20.0, traded=True),
                baja("amigo", "rival", clock=158.0, elapsed=22.0),
            ],
        )
        self.assertIn("amigo la vengó 2s después", describe_round(r)[0])

    def _vengada_a_los_4s(self):
        # `traded` lo dejo puesto el import, con la ventana que habia ese dia
        return ronda(
            [jugador(YO, yo=True, died=True, survived=False, death_elapsed=20.0),
             jugador("amigo"), jugador("rival", equipo=1)],
            [
                baja("rival", YO, clock=160.0, elapsed=20.0, traded=True),
                baja("amigo", "rival", clock=156.0, elapsed=24.0),
            ],
        )

    @override_settings(TRADE_WINDOW_SECONDS=5)
    def test_el_trade_dice_quien_con_una_ventana_mas_larga(self):
        self.assertIn("amigo la vengó 4s después", describe_round(self._vengada_a_los_4s())[0])

    @override_settings(TRADE_WINDOW_SECONDS=3)
    def test_no_depende_de_la_ventana_de_hoy(self):
        """La ventana se achico despues de importar y sin `recompute`."""
        self.assertIn("amigo la vengó 4s después", describe_round(self._vengada_a_los_4s())[0])

    def test_vengada_sin_la_baja_en_el_feed_no_inventa_quien(self):
        r = self._vengada_a_los_4s()
        r["events"].pop()
        self.assertIn("Se vengó enseguida.", describe_round(r)[0])

    def test_muerte_sin_asesino_no_inventa_uno(self):
        r = ronda(
            [jugador(YO, yo=True, died=True, survived=False, death_elapsed=15.0),
             jugador("rival", equipo=1)],
            [baja(YO, "", clock=165.0, elapsed=15.0, kind="Death")],
        )
        self.assertIn("sin asesino registrado", describe_round(r)[0])

    def test_sin_eventos_no_hay_frase_de_apertura(self):
        r = ronda([jugador(YO, yo=True)], [])
        self.assertFalse(any("primer duelo" in f for f in describe_round(r)))


class TeamkillQueAbreTests(TestCase):
    def _frase(self, actor, target):
        r = ronda(
            [jugador(YO, yo=True), jugador("Seba"), jugador("Nico"),
             jugador("Kaid_", equipo=1), jugador("Wamai", equipo=1)],
            [baja(actor, target, clock=160.0, elapsed=20.0)],
        )
        return describe_round(r)[0]

    def _es(self, frase, esperada):
        # entera: ni duelo, ni "abrio la ronda", ni si alguien la vengo
        self.assertEqual(frase, esperada)

    def test_tuyo(self):
        self._es(self._frase(YO, "Seba"), "La primera baja fue un teamkill: a los 20s mataste a Seba.")

    def test_sufrido(self):
        self._es(self._frase("Seba", YO), "La primera baja fue un teamkill: a los 20s te mató Seba.")

    def test_entre_companeros(self):
        self._es(
            self._frase("Seba", "Nico"),
            "La primera baja fue un teamkill de tu equipo: a los 20s Seba mató a Nico.",
        )

    def test_del_rival(self):
        self._es(
            self._frase("Kaid_", "Wamai"),
            "La primera baja fue un teamkill del rival: a los 20s Kaid_ mató a Wamai.",
        )

    def test_un_suicidio_no_es_teamkill(self):
        self.assertNotIn("teamkill", self._frase("Seba", "Seba"))

    def test_un_autor_que_no_esta_en_la_ronda_no_es_teamkill(self):
        self.assertIn("perdió el primer duelo", self._frase("fantasma", "Seba"))


class DesventajaTests(TestCase):
    def test_suma_los_segundos_en_inferioridad(self):
        """Dos bajas propias seguidas: 4v5 desde los 160 hasta el final."""
        r = ronda(
            [jugador(YO, yo=True, died=True, survived=False, death_elapsed=20.0),
             jugador("amigo"), jugador("rival", equipo=1), jugador("rival2", equipo=1)],
            [baja("rival", YO, clock=160.0, elapsed=20.0)],
        )
        frase = next(f for f in describe_round(r) if "inferioridad" in f)
        self.assertIn("140s se jugaron", frase)  # de 160 a clock_end 20

    def test_no_menciona_desventajas_irrelevantes(self):
        """Menos de 5 segundos abajo no es una frase que valga la pena."""
        r = ronda(
            [jugador(YO, yo=True), jugador("amigo", died=True, survived=False),
             jugador("rival", equipo=1)],
            [
                baja("rival", "amigo", clock=25.0, elapsed=155.0),
                baja(YO, "rival", clock=22.0, elapsed=158.0),
            ],
        )
        self.assertFalse(any("inferioridad" in f for f in describe_round(r)))

    def test_estar_arriba_no_se_menciona(self):
        r = ronda(
            [jugador(YO, yo=True, kills=1), jugador("rival", equipo=1, died=True, survived=False)],
            [baja(YO, "rival", clock=160.0, elapsed=20.0)],
        )
        self.assertFalse(any("inferioridad" in f for f in describe_round(r)))


class AbandonosTests(TestCase):
    """Quien se va deja a su equipo con uno menos, igual que si hubiera muerto."""

    def _frase(self, *eventos):
        r = ronda(
            [jugador(YO, yo=True), jugador("Seba"), jugador("Nico"),
             *(jugador(n, equipo=1) for n in ("Kaid_", "Wamai", "Thorn"))],
            list(eventos), clock_end=60.0, duration=120.0,
        )
        return next((f for f in describe_round(r) if "inferioridad" in f), None)

    @staticmethod
    def _se_va(nick, clock, kind="PlayerLeave"):
        return baja(nick, "", clock=clock, elapsed=180.0 - clock, kind=kind)

    BAJA_TUYA = staticmethod(lambda: baja(YO, "Kaid_", clock=100.0, elapsed=80.0))
    TU_MUERTE = staticmethod(lambda: baja("Wamai", YO, clock=80.0, elapsed=100.0))

    def test_un_companero_que_se_va_deja_en_inferioridad(self):
        # abajo de 170 a 100 y de 80 a 60
        frase = self._frase(self._se_va("Seba", 170.0), self.BAJA_TUYA(), self.TU_MUERTE())
        self.assertEqual(frase, "De los 120s de acción, 90s se jugaron con tu equipo en inferioridad.")

    def test_da_lo_mismo_que_si_hubiera_muerto(self):
        ido = self._frase(self._se_va("Seba", 170.0), self.BAJA_TUYA(), self.TU_MUERTE())
        muerto = self._frase(self._se_va("Seba", 170.0, "Death"), self.BAJA_TUYA(), self.TU_MUERTE())
        self.assertIsNotNone(ido)
        self.assertEqual(ido, muerto)

    def test_irse_en_preparacion_cuenta_desde_el_inicio(self):
        """El reloj de la preparacion (45 a 0) no es el de la accion."""
        for reloj in (30.0, 0.0):
            with self.subTest(reloj=reloj):
                frase = self._frase(self._se_va("Seba", reloj), self.BAJA_TUYA(), self.TU_MUERTE())
                self.assertIn("100s se jugaron", frase or "")

    def test_un_rival_que_se_va_no_te_deja_abajo(self):
        self.assertIsNone(self._frase(self._se_va("Kaid_", 170.0), self.TU_MUERTE()))

    def test_caer_y_despues_irse_descuenta_una_vez(self):
        frase = self._frase(
            baja("Wamai", "Seba", clock=170.0, elapsed=10.0), self._se_va("Seba", 160.0),
            self.BAJA_TUYA(), self.TU_MUERTE(),
        )
        self.assertIn("90s se jugaron", frase)

    def test_un_reloj_en_cero_al_final_no_pasa_del_cierre(self):
        """Sin un evento posterior no se sabe cuando se fue: cuenta de menos."""
        frase = self._frase(self.TU_MUERTE(), self._se_va("Seba", 0.0))
        self.assertIn("20s se jugaron", frase)

    def test_cualquier_evento_posterior_delata_la_preparacion(self):
        """El reloj que sube puede traerlo un evento que no es baja."""
        cambio = self._se_va(YO, 178.0, "OperatorSwap")
        frase = self._frase(self._se_va("Seba", 30.0), cambio)
        self.assertIn("120s se jugaron", frase or "")

    def test_quien_no_esta_en_la_ronda_no_resta_al_irse(self):
        self.assertIsNone(self._frase(self._se_va("fantasma", 170.0)))

    def test_irse_y_despues_figurar_caido_descuenta_una_vez(self):
        """Con dos descuentos la baja tuya no alcanzaria a emparejar."""
        frase = self._frase(
            self._se_va("Seba", 170.0), self._se_va("Seba", 165.0, "Death"), self.BAJA_TUYA(),
        )
        self.assertIn("70s se jugaron", frase)

    def test_irse_no_es_la_primera_baja(self):
        r = ronda(
            [jugador(YO, yo=True), jugador("Seba"), jugador("Kaid_", equipo=1)],
            [self._se_va("Seba", 170.0), baja(YO, "Kaid_", clock=100.0, elapsed=80.0)],
        )
        self.assertIn(f"A los 80s tu equipo abrió la ronda: {YO} mató a Kaid_.", describe_round(r)[0])


class MiRondaTests(TestCase):
    def test_bajas_y_supervivencia(self):
        r = ronda([jugador(YO, yo=True, kills=2, one_vx=2)], [])
        self.assertIn("Hiciste 2 bajas, cerraste un 1v2 y sobreviviste.", describe_round(r))

    def test_una_baja_va_en_singular(self):
        r = ronda([jugador(YO, yo=True, kills=1)], [])
        self.assertIn("Hiciste 1 baja y sobreviviste.", describe_round(r))

    def test_muerte_sin_trade(self):
        r = ronda(
            [jugador(YO, yo=True, died=True, survived=False, untraded_death=True, death_elapsed=45.0)],
            [],
        )
        self.assertIn("Moriste a los 45s sin que nadie te tradeara.", describe_round(r))

    def test_muerte_tradeada(self):
        r = ronda(
            [jugador(YO, yo=True, died=True, survived=False, death_elapsed=45.0)],
            [],
        )
        self.assertIn("Moriste a los 45s y te tradearon.", describe_round(r))


class CierreTests(TestCase):
    def test_eliminacion(self):
        r = ronda([jugador(YO, yo=True)], [])
        self.assertIn("La ronda se cerró por eliminación.", describe_round(r))

    def test_condicion_incierta_lo_dice(self):
        r = ronda([jugador(YO, yo=True)], [], win_condition="", win_condition_certain=False)
        self.assertIn("no expone cómo se cerró", describe_round(r)[-1])

    def test_sin_ganador_dice_que_no_se_sabe(self):
        r = ronda([jugador(YO, yo=True)], [], my_team_won=None,
                  win_condition="", win_condition_certain=False)
        self.assertEqual(describe_round(r)[-1], "El replay no dice quién ganó esta ronda.")
        r["my_team_won"] = False
        self.assertIn("no expone cómo se cerró", describe_round(r)[-1])

    def test_plant_probable_se_marca_como_probable(self):
        r = ronda(
            [jugador(YO, yo=True)],
            [],
            win_condition="",
            win_condition_certain=False,
            possible_plant=True,
            clock_end=45.0,
        )
        self.assertIn("plant probable", describe_round(r)[-1])


class RondaVaciaTests(TestCase):
    def test_una_ronda_sin_nada_no_revienta(self):
        self.assertIsInstance(describe_round({}), list)

    def test_sin_jugador_propio_no_habla_en_primera_persona(self):
        r = ronda([jugador("otro")], [])
        self.assertFalse(any("Moriste" in f or "Hiciste" in f for f in describe_round(r)))


class ApiTests(TestCase):
    def test_el_detalle_de_partida_trae_el_resumen(self):
        from .factories import make_event, make_match, make_round, make_round_player

        match = make_match(index=0)
        rnd = make_round(match, 0)
        make_round_player(rnd, kills=1)
        make_round_player(rnd, username="rival", is_me=False, team_index=1)
        make_event(rnd, 0, "rival", YO, clock=150.0)

        data = self.client.get(f"/api/matches/{match.id}/").json()
        resumen = data["rounds"][0]["summary"]
        self.assertTrue(resumen)
        self.assertIn("primer duelo", " ".join(resumen))

    def test_el_abandono_llega_al_detalle(self):
        from .factories import make_event, make_match, make_round, make_round_player

        match = make_match(index=0)
        rnd = make_round(match, 0)
        make_round_player(rnd, kills=0, died=False)
        make_round_player(rnd, username="amigo", is_me=False)
        for rival in ("rival", "rival2"):
            make_round_player(rnd, username=rival, is_me=False, team_index=1)
        make_event(rnd, 0, "amigo", kind="PlayerLeave", clock=150.0)

        data = self.client.get(f"/api/matches/{match.id}/").json()
        self.assertIn("120s se jugaron con tu equipo en inferioridad", " ".join(data["rounds"][0]["summary"]))
