# 171. El 1vX cuenta como baja un teamkill propio

estado: aprobado
candado: release 2026-12-24T01:14Z
rama: claude/equipo-dev/171-1vx-cuenta-un-teamkill-propio
tipo: bug
epica: -
area: backend
prioridad: 1
fuente: ALCANCE.md T38 (revision de la 163, 20261223T2215Z-r6it25)
archivos: backend/replays/analytics/metrics.py, backend/replays/recompute.py, backend/tests/test_clutch.py, backend/tests/test_player_stats.py, backend/tests/test_recompute.py, docs/metricas.md
turnos: po 20261223T2302Z-r6it29, arquitecto 20261224T0014Z-r6it33, dev 20261224T0021Z-r6it34, revisor 20261224T0034Z-r6it36, qa 20261224T0103Z-r6it37, release 20261224T0103Z-r6it37

## PR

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

(arquitecto 20261224T0014Z-r6it33, sobre dev ac5dd981) Se puede tomar ya: ninguna rama abierta toca estos archivos, salvo `metricas.md` en otras filas.
Filtros duros: pasa (sin migracion, red ni dependencias). Probado en un spike con la suite entera de Django.

**Una premisa corregida:** la ficha decia que ningun test de `one_vx` cambia. Uno si: `test_sin_abandonos_da_lo_mismo_que_el_parser`
(`test_player_stats.py`) compara 3000 rondas al azar contra `pydissect.stats`, con teamkills incluidos, y se pone rojo con el arreglo (es el
unico de los 1666). No se borra ni se achica: cambia contra que se compara (abajo).

**La regla.** En el segundo recorrido de `metrics.one_vx`, una baja del ultimo en pie suma solo si la victima no es de su equipo:

```python
if (e.get("kind") == KILL and e.get("actor") == ultimo and quedan < 2
        and team_of.get(e.get("target")) != equipo):
```

`equipo` ya es el del ultimo en pie. Una victima que no figura da `None` y sigue sumando, como en `bajas_a_rivales`. Un suicidio guardado como `Kill`
tambien deja de sumar: es la misma regla y hoy un 1v2 ganado asi sale 1v3. Lo demas no se toca: quien es el ultimo, cuando quedo solo (el teamkill
sigue descontando a su victima) y los rivales vivos al final. No se reemplaza por `clutch_vs`: cambiaria la definicion (P10).

**Resultado del spike** (hoy -> con el arreglo): teamkill con los dos rivales vivos y los matas, 3 -> 2; teamkill con uno vivo al final, 3 -> 2; teamkill
con los dos ya muertos, 1 -> 0; victima desconocida, 3 -> 3; suicidio como `Kill` despues de un 1v2, 3 -> 2.

**Archivos:**
- `metrics.py`: la condicion y el docstring de `one_vx`: pasa a «con dos diferencias» (abandonos, ficha 69; una baja a un compañero no suma, por la
  decision de la ficha 67), y «sin abandonos da exactamente lo de r6-dissect» a «sin abandonos ni teamkills».
- `recompute.py`: solo el docstring del modulo, donde dice por que se rehace `one_vx`. El codigo ya lo recalcula.
- `docs/metricas.md`, fila **1vX (clutch)**: «Una diferencia con r6-dissect» pasa a dos; la segunda: «tus bajas son solo a rivales (la regla de *Bajas /
  muertes*): matar a un compañero o a ti mismo no suma al `X`, aunque te deje solo; si los rivales ya habian caido, no hay 1vX». La frase de `recompute`
  que ya esta vale para las dos.

**Tests** (todos en Django: no hay pantalla nueva):
- `test_clutch.py`, `OneVxTests`, con un 2v2 propio: `test_matar_a_tu_companero_no_suma_al_x` (da 2, igual que `clutch_vs`);
  `test_un_teamkill_con_los_rivales_muertos_no_es_un_1vx` (nadie cobra); `test_un_suicidio_como_kill_no_suma_al_x` (2);
  `test_una_baja_a_un_nick_desconocido_suma_al_x` (3, la que se rompe si se compara con «es rival»).
- `test_player_stats.py`, `OneVxParidadTests`: el test al azar conserva su feed, su semilla y su piso de 300 rondas con clutch. Lo que cambia es el feed
  que recibe el **parser**: cada `kill` entre dos del mismo equipo se pasa como `DEATH` de la victima. Asi el parser descuenta al muerto sin sumar la baja,
  que es justo la regla. Nombre: `test_sin_abandonos_un_teamkill_vale_como_una_muerte_sin_autor`. En el spike: 0 diferencias en 3000 con el arreglo y 160
  sin el, 523 rondas con clutch. Verlo en rojo con el codigo de hoy.
- `test_recompute.py`, `RecomputeOneVxTests` o una clase al lado: una ronda con el teamkill y los rivales ya muertos, `recompute`, `one_vx` forzado a 1;
  `test_recompute_saca_el_1vx_de_un_teamkill` (queda 0 y `players_changed` 1) y la segunda corrida sin cambios.

**Orden:** los cuatro casos y la paridad en rojo -> la condicion -> `recompute` -> docstrings y `metricas.md`.

**Que mueve y que no.** El rating suma 0,7 por `one_vx > 0`: baja solo en las rondas del segundo caso, tambien en Records, el buscador («Ganaste un 1vX»), el
resumen de la ronda y la lista de clutches. En el primero cambia el `X` que se muestra y no el rating. `clutch_vs`, `clutch_kills` y la conversion no se mueven.

**Puede romperse:** nada en `seed_demo` (guarda `one_vx` a mano, sin teamkills). Lo ya importado queda con el valor viejo hasta correr `recompute`.

**Verificacion manual (en el PC):** `manage.py backup`; `recompute --dry-run` dice cuantas filas cambian (0 si nunca hubo un teamkill estando solo);
`recompute`; otra vez `--dry-run`, «Nada que recalcular».

Skills: no aplica (una condicion con su regla ya escrita en el repo).
Skills del repo: testing-strategy (casos con nombre para cada borde y un oraculo independiente al azar; nada en vitest ni e2e)
OMC: plan=APPROVE (pasada propia, sin subagentes: tres opciones, descartadas igualar a `clutch_vs` y tocar `pydissect`) · revisión=— · verificación=—

## Implementacion

(dev 20261224T0021Z-r6it34, sobre dev ac5dd981) Hecho como el diseno, sin desvios.

- **Causa:** el segundo recorrido de `metrics.one_vx` sumaba toda baja del ultimo en pie sin mirar el equipo de la victima; `clutch_vs` y
  `bajas_a_rivales` si lo miran. El arreglo es esa condicion, con el `equipo` que la funcion ya tenia.
- **Codigo:** `metrics.py` (condicion y docstring). `recompute.py`, solo el docstring. `metricas.md`, fila **1vX (clutch)**, con las dos diferencias.
- **Tests vistos en rojo antes del arreglo** (`manage.py test tests.test_clutch tests.test_player_stats tests.test_recompute`, 5 fallas):

| criterio | test | antes -> ahora |
|---|---|---|
| teamkill con los dos rivales vivos | `test_matar_a_tu_companero_no_suma_al_x` | 3 -> 2, como `clutch_vs` |
| teamkill con los rivales muertos | `test_un_teamkill_con_los_rivales_muertos_no_es_un_1vx` | 1 -> 0 |
| suicidio guardado como `Kill` | `test_un_suicidio_como_kill_no_suma_al_x` | 3 -> 2 |
| victima desconocida sigue sumando | `test_una_baja_a_un_nick_desconocido_suma_al_x` | 3 -> 3 (guardia: verde desde el principio) |
| paridad con el parser, 3000 rondas al azar | `test_sin_abandonos_un_teamkill_vale_como_una_muerte_sin_autor` | con diferencias -> 0 |
| `recompute` corrige lo guardado | `test_recompute_saca_el_1vx_de_un_teamkill` | 0 filas -> 1 fila, y la segunda corrida sin cambios |

- El test de paridad reemplaza a `test_sin_abandonos_da_lo_mismo_que_el_parser`: mismo feed, semilla y piso de 300 rondas con clutch; solo cambia que
  el parser recibe cada teamkill como una muerte sin autor (`sin_teamkills`). No se borro ninguna comprobacion.
- **No se hizo:** nada pendiente. No se toco `glosario.js`: «tus bajas» ya significa bajas a rivales.
- `verificar.sh`: VERDE be0fdf35b (1671 tests backend, 613 vitest, 195 e2e). Despues solo cambio esta ficha.

### Verificar en el PC

`manage.py backup`; `manage.py recompute --dry-run` (cuantas filas cambian: 0 si nunca hubo un teamkill estando solo); `manage.py recompute`; otra vez
`--dry-run`, que no deje nada por cambiar.

Skills: no aplica (una condicion con su regla ya escrita en el repo).
Skills del repo: systematic-debugging (causa arriba, contrastada con `clutch_vs`), test-driven-development (5 rojos antes del codigo),
verification-before-completion (`verificar.sh` de este turno). De turno, code-simplification (skillsf99): condicion en su lugar, sin ayudante nuevo ni
refactor de `one_vx`, que tiene mas de 50 lineas pero no es de esta ficha.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre a907209c (revisor 20261224T0034Z-r6it36), con dev 3bcf0b63 adentro. A ciegas primero, despues la ficha.

- [estilo] [LOW] `backend/replays/analytics/metrics.py:23`
  Que pasa: la tabla de definiciones del modulo todavia nombra una sola diferencia de `one_vx` con r6-dissect (el abandono).
  Por que es cierto: el docstring de la funcion y `metricas.md` ya dicen dos; esa linea no se toco.
  Arreglo sugerido: «... quien se fue (PlayerLeave) esta fuera de la ronda y un teamkill no suma». No frena; se puede hacer con la proxima ficha
  que toque el archivo.

**Que se probo:**
- Oraculo aparte, escrito desde `metricas.md` y sin mirar el diseno (indice del evento que te deja solo, mas rivales en pie al final), con abandonos,
  muertes sin autor, teamkills, suicidios y victimas desconocidas: 58.210 rondas al azar, 21.625 con 1vX, **0 diferencias**. Con el codigo de dev, 9.278.
  Quedaron afuera 1.790 en que el ultimo del ganador se fue en vez de caer: esa regla es de la ficha 69 y no cambia.
- Dev contra la rama en otras 60.000 rondas: cambian 474 y todas tienen un teamkill o un suicidio; en las 53.282 sin ninguno, nada. El `X` solo baja.
- Mutaciones: sin la condicion caen 5 tests; comparando con «es rival» cae el del nick desconocido; mirando solo el suicidio caen 4.
- Faltaba una prueba con las dos diferencias juntas: sumo `test_un_abandono_y_un_teamkill_en_la_misma_ronda` (3; con el codigo de dev, 4).
- Criterios: los cinco cubiertos por un test o por el texto (`one_vx` y la fila **1vX (clutch)** de `metricas.md`). El import y `recompute` llaman a la
  misma funcion. El diff no sale de `archivos:`. El texto del glosario sigue valiendo.
- `verificar.sh`: VERDE a907209ce (1692 tests backend, 613 vitest, 195 e2e). Despues solo cambio esta ficha.

Veredicto: aprobar.

Skills: statistical-analysis (de turno, skillsf99: separar las rondas con y sin teamkill y contar cuantas sostienen cada numero).
Skills del repo: verification-before-completion.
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
- [LOW] La tabla de cabecera de `metrics.py` y el docstring de `manage.py recompute` nombran solo el abandono. No frena: va a `ALCANCE.md` (T43).
- `verificar.sh`: VERDE f0505b6ef (1692 tests backend, 613 vitest, 195 e2e).

Skills del repo: validate-data (listo para compartir: tres cifras recalculadas a mano, sin tasas sin `n` nuevas), accessibility-review (arriba),
verification-before-completion. De turno, accessibility (skillsf99): nombre y rol, contraste, foco, objetivo y reflujo de las pantallas del 1vX.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
