# 176. Una ronda no tiene ganador si el marcador no lo dice

estado: propuesto
candado: arquitecto 2026-12-24 01:29 (20261224T0128Z-r6it39)
rama: -
tipo: bug
epica: -
area: parser
prioridad: 1
fuente: ALCANCE.md P2 y P11 (issues #130, #133 y #134 de r6-dissect); repro del PO sobre dev b17f188d en `round_end`
archivos: backend/pydissect/events.py, backend/replays/analytics/metrics.py, backend/replays/ingest.py, backend/tests/test_round_end.py, backend/tests/test_metrics.py, docs/formato-rec.md
turnos: po 20261224T0123Z-r6it38

## PR

## Que gana quien usa la app

El winrate de rondas deja de sumar victorias y derrotas que el replay no dice. Hoy, desde Y9S4, si el marcador de la cabecera no sube para nadie la
ronda se le da al equipo 1, y si sube para los dos, al equipo 0: sale como ganada o perdida, sin aviso.

## Criterios de aceptacion

- [ ] Y9S4+: si sube solo un marcador, gana ese equipo, como hoy. Los tests de `test_round_end.py` siguen verdes sin tocarlos.
- [ ] Y9S4+: si no sube ninguno o suben los dos, y ningun equipo murio entero, la ronda queda sin ganador (`my_team_won` nulo). Test de los dos
      casos con un `.rec` sintetico importado de punta a punta, que falla con el codigo de hoy.
- [ ] En esos dos casos, si el feed muestra a un solo equipo muerto entero, gana el otro por eliminacion. Test.
- [ ] Una ronda sin ganador no le da un 1vX a nadie. Test: hoy `one_vx` toma al equipo 0 cuando no hay ganador.
- [ ] La partida guarda en `warnings` que rondas no traen un ganador legible, y el detalle, que ya muestra esos avisos, lo dice con tildes. Test.
- [ ] Antes de Y9S4 nada cambia. `docs/formato-rec.md` dice cuando el marcador no alcanza.

## Fuera de alcance

- El marcador y el resultado de la **partida**: siguen saliendo de la cabecera de la ultima ronda.
- Corregir lo ya importado sin releer los `.rec` (`recompute` no los abre; idea G11).
- Leer el kill feed con un formato nuevo (ideas P4 y P5).

## Notas del PO

- Reproducido en dev b17f188d con `.rec` sinteticos de Y11S3 y «YOUR TEAM» como equipo 1: 1-1 -> 1-1 y 1-2 -> 1-2 salen **ganadas**; 0-0 -> 1-1 sale
  **perdida**. `round_end` solo mira si subio el equipo 0 y le da el resto al 1.
- No contradice la decision del humano en la 38 («sigue mandando la cabecera»): manda cuando dice algo. Esto es cuando no dice nada.
- Los reportes de afuera son de archivos reales de Y11S3 e Y11S4, sobre r6-dissect: los dos equipos como ganadores en 3 de 5 rondas y la ultima ronda sin
  ganador. **No esta comprobado que la causa sea el marcador** ni que pase en los `.rec` del humano. Por eso el aviso en la partida: dice si pasa.
- El tercer reporte de P11 (nick de una baja que no esta en la lista) no rompe aca: `analyse_round` lo toma con un autor o una victima ajenos.
- Ojo con `player_round_stats` (`stats.py`), que tambien usa el equipo 0 si nadie gano; `analyse_round` pisa su 1vX, asi que en la app manda `one_vx`.
- El caso sin ganador ya existe en la app (`my_team_won` nulo) y sale de los winrates.

## Diseno

## Implementacion

## Revision

## QA

## Verificar en el PC

(QA lo completa.) Con `.rec` reales de Y9S4+: `import_replays --force` sobre una copia de la base y comparar que solo cambian las rondas con aviso.

## Pendiente

## Para el humano

(nada)
