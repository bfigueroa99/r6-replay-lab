"""Recalcula quien gano, bajas, trades y quien te venga (con la ventana), clutch y 1vX.

Los trades se guardan calculados al importar, asi que cambiar
`TRADE_WINDOW_SECONDS` en el `.env` no mueve nada hasta correr esto. Tambien
llena `clutch_vs` y `clutch_kills` en partidas importadas antes de que existieran y saca los
teamkills de las bajas y los headshots, y marca que aperturas quedaron
devueltas (tradeadas) y que companero vengo tu muerte (quien te venga) con
la ventana nueva. Rehace el 1vX, donde quien se fue de
la partida ya no cuenta como vivo. Rehace tambien el resultado de cada
partida: la que tiene un marcador que la regla de su tipo no cierra queda
incompleta:

    manage.py recompute --dry-run    # cuanto cambiaria
    manage.py recompute

Desde Y9S4 rehace tambien quien gano cada ronda: la que el replay no decide
queda sin ganador en vez de con uno supuesto. Una que no guardo los dos
marcadores no se toca.

No abre ningun `.rec`: todo lo que hace falta esta en la base. Limite: si una
partida importada antes trae un plant completo sin autor, la base no lo sabe, y
con el marcador mudo y el ataque muerto entero la ronda va a la defensa. Eso lo
corrige `import_replays --force`, si el `.rec` sigue ahi.
"""

from __future__ import annotations

from django.core.management.base import BaseCommand

from replays.analytics.metrics import trade_window
from replays.recompute import recompute


class Command(BaseCommand):
    help = (
        "Recalcula bajas y headshots (sin teamkills), trades, muertes sin trade, "
        "KST, aperturas devueltas y quien te venga (con la ventana configurada), clutch_vs, "
        "clutch_kills, 1vX, quien gano cada ronda desde Y9S4 (la que el replay no decide queda sin "
        "ganador) y el resultado de cada partida. Un plant sin autor de una partida importada "
        "antes no esta en la base: esa ronda la corrige import_replays --force."
    )

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--window",
            type=float,
            default=None,
            help="Ventana en segundos. Por defecto, la del .env.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Muestra que cambiaria sin tocar la base.",
        )

    def handle(self, *args, **options) -> None:
        window = options["window"] if options["window"] is not None else trade_window()
        if window <= 0:
            self.stderr.write(self.style.ERROR("La ventana tiene que ser mayor que cero."))
            return

        result = recompute(window=window, dry_run=options["dry_run"])
        resumen = (
            f"{result.players_changed} filas de jugador (bajas, trades o clutch) y "
            f"{result.events_changed} eventos sobre {result.rounds} rondas, "
            f"{result.winners_changed} rondas (ganador o condicion), "
            f"{result.matches_changed} partidas (resultado) y "
            f"{result.warnings_changed} partidas (avisos)"
        )
        quedan = (
            f" {result.without_winner} rondas quedan sin ganador." if result.without_winner else ""
        )

        if not result.changed:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Nada que recalcular con ventana de {window:g}s: "
                    f"las {result.rounds} rondas ya estan al dia.{quedan}"
                )
            )
        elif options["dry_run"]:
            self.stdout.write(
                self.style.WARNING(f"[dry-run] con {window:g}s cambiarian {resumen}.{quedan}")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f"Con ventana de {window:g}s se actualizaron {resumen}.{quedan}")
            )
