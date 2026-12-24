# 171. El 1vX cuenta como baja un teamkill propio

estado: entregado
candado: -
rama: claude/equipo-dev/171-1vx-cuenta-un-teamkill-propio
tipo: bug
epica: -
area: backend
prioridad: 1
fuente: ALCANCE.md T38 (revision de la 163, 20261223T2215Z-r6it25)
archivos: backend/replays/analytics/metrics.py, backend/replays/recompute.py, backend/tests/test_clutch.py, backend/tests/test_player_stats.py, backend/tests/test_recompute.py, docs/metricas.md
turnos: po 20261223T2302Z-r6it29, arquitecto 20261224T0014Z-r6it33, dev 20261224T0021Z-r6it34, revisor 20261224T0034Z-r6it36, qa 20261224T0103Z-r6it37, release 20261224T0103Z-r6it37

## PR

`[equipo-dev][backend] El 1vX no cuenta un teamkill como baja`. Solo backend, sin migracion. Lo importado antes se corrige con `manage.py recompute`.
La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

Los clutches y el rating dejan de premiar matar a tu ultimo compañero. Hoy, si eso pasa y tu equipo gana, el «1v2» sale como 1v3, y con los
rivales ya muertos aparece un 1v1 que nunca existio y que suma al rating.

## Criterios de aceptacion

- [x] 2v2 en que matas a tu compañero con los dos rivales vivos y ganas: `one_vx` da 2, igual que `clutch_vs`; hoy da 3. Test.
- [x] El mismo teamkill con los dos rivales ya muertos: `one_vx` da 0; hoy da 1. Test.
- [x] Una baja propia a un rival estando solo sigue sumando, y una victima que no figura en la ronda tambien (la regla de `bajas_a_rivales`). Los
      tests de `one_vx` de `test_clutch.py` no cambian; el de paridad con el parser si (ver `## Diseno`).
- [x] `manage.py recompute` corrige lo importado antes: test con una fila guardada con el valor viejo. Sin migracion.
- [x] El docstring de `one_vx` y la fila **1vX (clutch)** de `docs/metricas.md` nombran esta segunda diferencia con r6-dissect.

## Fuera de alcance

- `clutch_vs` y `clutch_kills`: ya estan bien. `pydissect/stats.py`, que sigue a r6-dissect a proposito.
- Los otros dos casos raros que hereda de r6-dissect (baja repetida, ronda sin ganador conocido).

## Notas del PO

- Reproducido en dev 2dab3de0 con `metrics.one_vx`: da 3 y 1 en los dos casos de arriba.
- No es una definicion nueva (P10): `metricas.md` ya dice «tus bajas», y el humano decidio en la ficha 67 que un teamkill no es una baja.
- El `x += 1` de `one_vx` no mira el equipo de la victima. QA: va con `## Verificar en el PC` por el `recompute`.

## Diseno

(arquitecto 20261224T0014Z-r6it33, sobre dev ac5dd981) El detalle, en `git log`. En el segundo recorrido de `metrics.one_vx`, una baja del ultimo en
pie suma solo si la victima no es de su equipo; una victima que no figura sigue sumando, como en `bajas_a_rivales`, y un suicidio guardado como `Kill` no.
Premisa corregida: el test de paridad con el parser si cambia, porque traia teamkills; se compara contra el parser con cada teamkill como una muerte
sin autor. Descartado: igualar a `clutch_vs` (cambia la definicion, P10) y tocar `pydissect/stats.py`.

Skills del repo: testing-strategy
OMC: plan=APPROVE (pasada propia, sin subagentes) · revisión=— · verificación=—

## Implementacion

(dev 20261224T0021Z-r6it34, sobre dev ac5dd981) Como el diseno, sin desvios: la condicion y el docstring en `metrics.py`, el docstring de
`recompute.py` y la fila **1vX (clutch)** de `metricas.md`. Cinco tests vistos en rojo antes del arreglo, mas la guardia del nick desconocido.

### Verificar en el PC

`manage.py backup`; `manage.py recompute --dry-run` (cuantas filas cambian: 0 si nunca hubo un teamkill estando solo); `manage.py recompute`; otra vez
`--dry-run`, que no deje nada por cambiar.

Skills del repo: systematic-debugging, test-driven-development, verification-before-completion. De turno, code-simplification (skillsf99).
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre a907209c (revisor 20261224T0034Z-r6it36). Aprobar. Un LOW sin arreglar: la tabla de cabecera de `metrics.py` nombra solo el abandono
(T44 de `ALCANCE.md`). Oraculo aparte desde `metricas.md`: 58.210 rondas al azar, 0 diferencias (con el codigo de dev, 9.278); en las rondas sin teamkill
ni suicidio nada cambia. Sumo `test_un_abandono_y_un_teamkill_en_la_misma_ronda`.

Skills: statistical-analysis (de turno, skillsf99). Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo LOW (0 arreglados; pasada propia, sin subagente) · verificación=—

## QA

2026-12-24 sobre f0505b6e (qa 20261224T0103Z-r6it37). Veredicto: aprobado.

Tres partidas sinteticas (14 rondas) importadas con `ingest.import_match_folder` de verdad y el codigo de **dev** (solo se reemplazo el lector del
`.rec`); despues, `recompute` de la rama sobre esa misma base y una importacion aparte con la rama.

| criterio | evidencia |
|---|---|
| teamkill con los dos rivales vivos | R1: 3 -> 2, igual que su `clutch_vs`; la ronda dice «cerraste un 1v2» y el chip `1v2` |
| teamkill con los rivales muertos | R2: 1 -> 0; sin chip ni frase de 1vX, y fuera de Rondas («Ganaste un 1vX», 10 -> 9) y de la lista de Compañeros |
| rival solo y victima desconocida | R3 (nick sin fila): 3 -> 3; partida de un solo jugador en tu equipo, 2 -> 2; tests de `one_vx` viejos sin tocar |
| `recompute` | `--dry-run`: 8 filas, 0 eventos, 0 partidas; aplicado: 8; otra vez `--dry-run`: «Nada que recalcular». Base == importar de nuevo |
| textos | docstring de `one_vx` y fila **1vX (clutch)** con las dos diferencias; `migrate --check` 0, sin migracion |

- Tambien 3 -> 2 el suicidio como `Kill`, el teamkill con un rival vivo al final, el compañero que hace el clutch y la ronda sin ganador conocido (que
  sigue contando el equipo 0, como dice `metricas.md`). Un rival que mata al suyo con los tuyos ya muertos: 1 -> 0.
- API antes y despues, 27 rutas con bordes (`until=foo`, `page=-1`, `limit=-1`, filtros vacios, `kind` inventado, partida inexistente): 200 salvo el 404
  de la partida que no existe; con la base vacia igual; 0 trazas. Duelos, cierres y la conversion (`rounds/?kind=clutch-perdido`) no cambian.
- A mano contra la API: `rating_points` = (14 + 17 bajas + 0,3x10 + 0,5x8 - 0,5x2 - 0,4x4 + 0,7x9) / 14 = 2,979 (antes 3,029 = +0,7/14); `clutch_pct`
  9/14 = 64,3 (antes 71,4). El 1,00 de base se mueve con eso y el rating de las otras partidas sube 0,01 o 0,02: es lo esperado.
- Mutaciones: sin la condicion caen 6 tests; solo rivales conocidos, 1; solo el suicidio, 5; `recompute` sin rehacer `one_vx`, 4.
- Chromium (el diff no toca `frontend/src`; se miraron las pantallas que muestran el numero): chip a 8,26:1, foco visible de 2 px en pestañas y enlace,
  Enter abre la ronda y la partida, 320 px sin scroll de la pagina, consola limpia. Critical 0, Major 0.
- [LOW] La tabla de cabecera de `metrics.py` y el docstring de `manage.py recompute` nombran solo el abandono. No frena: va a `ALCANCE.md` (T44).
- `verificar.sh`: VERDE f0505b6ef (1692 tests backend, 613 vitest, 195 e2e).

Skills del repo: validate-data (listo para compartir: tres cifras recalculadas a mano, sin tasas sin `n` nuevas), accessibility-review (arriba),
verification-before-completion. De turno, accessibility (skillsf99): nombre y rol, contraste, foco, objetivo y reflujo de las pantallas del 1vX.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
