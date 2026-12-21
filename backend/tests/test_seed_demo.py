"""Tests del comando que siembra los datos del e2e.

El grueso de lo que hace el comando lo verifica el propio e2e (si el seed sale
mal, las pruebas de Playwright se caen). Lo que se prueba aca es lo que el e2e
no puede: que el comando **no** pise la base de un usuario que lo corrio en la
ventana equivocada, y que la forma de los datos sea la que las pruebas de
Playwright dan por hecha.
"""

from __future__ import annotations

from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from externo import enlaces
from replays.management.commands.seed_demo import PERFIL
from replays.models import Match, PerfilUbisoft, Player, Round, RoundPlayer

from .factories import make_match


def sembrar(**opciones) -> str:
    salida = StringIO()
    call_command("seed_demo", stdout=salida, **opciones)
    return salida.getvalue()


class GuardaTests(TestCase):
    def test_se_niega_si_ya_hay_partidas(self):
        """La proteccion que importa: no borrar el historial de nadie."""
        make_match(index=0)
        with self.assertRaises(CommandError) as caso:
            sembrar()
        self.assertIn("ya tiene partidas", str(caso.exception))
        self.assertEqual(Match.objects.count(), 1)

    def test_con_force_reemplaza(self):
        make_match(index=0)
        sembrar(force=True)
        self.assertFalse(Match.objects.filter(match_id__startswith="match-").exists())
        self.assertTrue(Match.objects.filter(match_id__startswith="demo-").exists())

    def test_sobre_una_base_vacia_no_hace_falta_force(self):
        sembrar()
        self.assertTrue(Match.objects.exists())


class FormaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        sembrar()

    def test_el_volumen_es_el_que_afirman_las_pruebas_de_playwright(self):
        # la cabecera de la app dice "29 partidas · 203 rondas" y el e2e lo afirma
        self.assertEqual(Match.objects.count(), 29)
        self.assertEqual(Round.objects.count(), sum(c for _, _, c, _ in PERFIL))
        self.assertEqual(Round.objects.count(), 203)

    def test_todas_las_rondas_duran_lo_que_afirma_el_e2e(self):
        # el e2e de "Rondas cortas y largas" da por hecho que todo cae en 135 s o mas
        self.assertFalse(Round.objects.exclude(clock_start=180).exists())
        self.assertFalse(Round.objects.exclude(clock_end=20).exists())
        self.assertFalse(Round.objects.filter(possible_plant=True).exists())

    def test_de_los_dos_clutches_ganados_uno_es_silencioso(self):
        ganados = RoundPlayer.objects.filter(is_me=True, clutch_vs__gt=0, round__my_team_won=True)
        por_mapa = {p.round.match.map_name: p.clutch_kills for p in ganados}
        self.assertEqual(por_mapa, {"Border": 1, "Bank": 0})

    def test_la_api_del_seed_da_un_silencioso_inferido_del_reloj(self):
        datos = self.client.get("/api/teammates/").json()
        self.assertEqual(
            datos["clutch_silent"],
            {"won": 2, "silent": 1, "silent_pct": 50.0,
             "by_condition": {"elimination": 0, "other": 1, "unknown": 0}},
        )
        self.assertEqual(
            [(f["label"], f["silent"]) for f in datos["clutch_conversion"]], [("1v1", 1), ("1v2", 0)]
        )

    def test_la_ronda_del_clutch_silencioso_es_la_unica_inferida(self):
        # una ficha futura que siembre otra ronda inferida ajusta este numero
        inferidas = Round.objects.filter(win_condition_certain=False)
        self.assertEqual(inferidas.count(), 1)
        ronda = inferidas.get()
        self.assertEqual((ronda.match.map_name, ronda.my_side), ("Bank", "Attack"))

    def test_quien_te_venga_del_seed_es_el_que_afirma_el_e2e(self):
        # humo.spec.js lee esta tabla en Compañeros con la muestra por defecto (10)
        filas = {
            r["username"]: (r["avenged"], r["alive_not_avenged"], r["avenge_rate"])
            for r in self.client.get("/api/teammates/").json()["synergy"]
        }
        self.assertEqual(
            filas,
            {"Chamo": (0, 72, 0.0), "Seba": (7, 113, 5.8), "Nico": (6, 81, 6.9)},
        )

    def test_hay_un_solo_jugador_principal(self):
        self.assertEqual(Player.objects.filter(is_me=True).count(), 1)
        self.assertEqual(RoundPlayer.objects.filter(is_me=True).count(), 203)

    def test_ninguna_partida_mezcla_sitios_de_otro_mapa(self):
        """Cortar las partidas sobre la lista plana dejaba rondas de Bank dentro
        de una partida etiquetada Border. Es dato imposible, y el e2e lo habria
        dado por bueno sin darse cuenta."""
        por_mapa: dict[str, set[str]] = {}
        for mapa, sitio, _, _ in PERFIL:
            por_mapa.setdefault(mapa, set()).add(sitio)
        for rnd in Round.objects.select_related("match"):
            self.assertIn(
                rnd.site,
                por_mapa[rnd.match.map_name],
                f"{rnd.site} no existe en {rnd.match.map_name}",
            )

    def test_cada_ronda_tiene_companeros_y_rivales(self):
        rnd = Round.objects.first()
        self.assertGreaterEqual(rnd.players.filter(team_index=0, is_me=False).count(), 2)
        self.assertGreaterEqual(rnd.players.filter(team_index=1).count(), 3)

    def test_los_profile_id_tienen_forma_real_y_no_cambian(self):
        """El e2e afirma la URL de stats.cc con este id exacto."""
        yo = Player.objects.get(is_me=True)
        self.assertEqual(yo.profile_id, "14c9dacd-69a1-5ae1-80d8-ce1b96f8948f")
        for player in Player.objects.all():
            self.assertTrue(enlaces.es_profile_id(player.profile_id), player.username)

    def test_trae_una_consulta_a_ubisoft_guardada(self):
        """Sin red en el e2e, es la unica forma de que el panel con datos se renderice."""
        perfil = PerfilUbisoft.objects.get(player__is_me=True)
        ranked = perfil.datos["tableros"]["ranked"]
        self.assertEqual(ranked["rango"], "Oro 1")
        self.assertEqual(ranked["temporada"], "Y10S2")
        self.assertEqual(PerfilUbisoft.objects.count(), 1)
