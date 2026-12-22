# 139. Rondas perdidas sobreviviendo

estado: aprobado
candado: -
rama: claude/equipo-dev/139-rondas-perdidas-sobreviviendo
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F11
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_perdidas_vivo.py, frontend/src/perdidasVivo.js, frontend/src/perdidasVivo.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261113T2318Z-chc2kiA, arquitecto 20261114T0040Z-c3LsMAo, dev 20261118T1211Z-cMNRUxv, revisor 20261207T1839Z-sf5dbine, dev 20261214T2331Z-cbFs9gF, revisor 20261221T2020Z-crmpqE6, qa 20261222T0031Z-c9P6Dh3

## PR

## Que gana quien usa la app

Cuantas rondas terminaste vivo y tu equipo igual las perdio, por lado y por
mapa, con la lista de las mas recientes para abrirlas: dice si te guardas de
mas cuando la ronda se esta perdiendo (en ataque, tiempo agotado o defuse; en
defensa, la bomba que entra mientras sigues vivo).

## Criterios de aceptacion

- [x] Agregado nuevo en `aggregates.py` (p. ej. `lost_alive(**filters)`)
      sobre `base_queryset`: por lado (`Attack`, `Defense`) y total, rondas
      perdidas (`Round.my_team_won is False`) con tu `RoundPlayer.survived`
      en `True`, sobre tus rondas perdidas de ese lado. Las rondas con
      `my_team_won` nulo no entran ni al numerador ni al denominador. Test
      Django con una ronda perdida vivo, una perdida muerto, una ganada vivo
      (no cuenta) y una sin resultado (fuera).
- [x] El mismo agregado por mapa (con la version del mapa, como el resto de
      las tablas por mapa) y los filtros globales aplicados; test con filtro
      de lado o de mapa.
- [x] Lista de las 10 rondas perdidas vivo mas recientes (partida, mapa,
      lado, numero de ronda) con enlace que abre esa ronda en el detalle
      (`?ronda=` como el resto de enlaces a ronda). Test del orden y del
      tope.
- [x] Panel en la UI (pagina a elegir por el Arquitecto, cerca de
      "Duración de la ronda" o "Estado al morir") con la ayuda que diga que
      cuenta; e2e sobre `seed_demo` con los numeros de la API y consola
      limpia.
- [x] Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Juzgar si quedarse vivo estuvo bien o mal: no hay coordenadas ni plants
  exactos en temporadas nuevas (`docs/formato-rec.md`); no se usa
  `possible_plant`.
- Señales del Coach sobre esto.
- Lo mismo para tus compañeros (idea C20 de `ALCANCE.md`).
- Marcar esas rondas en el detalle de partida (idea F27).

## Diseno

(arquitecto 20261114T0040Z-c3LsMAo, sobre dev f34baba) Filtros duros: pasa (`RoundPlayer.survived`
y `Round.my_team_won`, que ya se guardan al importar; no usa plants ni
coordenadas; sin red, sin dependencias, sin POST, sin migracion ni
`recompute`). Una sola forma obvia: sin arena ni consenso.

Implementar despues de que #135 se mergee: la 135 (`implementado`) tambien
toca `frontend/src/pages/Trends.jsx`. El resto de `archivos:` lo tocan casi
todas las ramas con cambios aditivos y no frena.

**Regla** (va tal cual a `metricas.md`). Sobre tus filas de
`base_queryset(**filters)` (todos los filtros globales aplican, lado
incluido: es tu ronda): rondas perdidas = `round__my_team_won is False`;
perdidas vivo = esas con `survived=True`. `pct` = perdidas vivo / perdidas,
por lado (`Attack`, `Defense`), total y por mapa con version. Rondas
ganadas y sin ganador (`my_team_won` nulo) no entran a ninguno de los dos
lados de la division. Una fila con `side` vacio cuenta en el total y en su
mapa, no en ningun lado (como el resto de los cortes por lado).

**Archivos:**
- `backend/replays/analytics/aggregates.py`: `PERDIDAS_VIVO_RECIENTES = 10`
  y `lost_alive(**filters) -> dict`, cerca de `by_round_length`. Tres
  consultas fijas: un `aggregate` con `Count(... filter=Q(...))` por lado
  (perdidas y perdidas vivo de `Attack`, `Defense` y total), un `values(*_MAPA)
  .annotate(...)` por mapa con `_etiquetar` (orden por `lost` desc, despues
  `map`), y las 10 mas recientes (`order_by("-round__match__played_at",
  "-round__number")`, `values("round__match_id", "round__number", "side",
  "round__match__played_at", *_MAPA)`). Devuelve `{"total": {"lost",
  "lost_alive", "pct"}, "sides": [{"side": "Attack", ...}, {"side":
  "Defense", ...}], "maps": [...], "recent": [{"match_id", "number",
  "side", "played_at", "map", "slug", "map_id"}]}`. `pct` con `_pct`
  (None sin perdidas).
- `backend/replays/views.py` + `urls.py`: `GET /api/rounds/lost-alive/` ->
  `lost_alive(**_filters(request))`. Endpoint propio y no dentro de
  `/api/trends/`: ese payload ya es grande y lo comparten varios paneles.
- `backend/tests/test_perdidas_vivo.py` (Django, `factories.py`):
  `test_cuenta_perdidas_vivo_sobre_perdidas` (perdida vivo, perdida muerto,
  ganada vivo, sin ganador vivo -> `lost 2`, `lost_alive 1`, `pct 50.0`);
  `test_parte_por_lado`; `test_una_ronda_sin_lado_cuenta_en_el_total_y_no_en_los_lados`;
  `test_por_mapa_con_version`; `test_el_filtro_de_lado_aplica`;
  `test_las_recientes_van_de_la_mas_nueva_a_la_mas_vieja_con_tope_de_10`
  (12 rondas perdidas vivo en 3 partidas -> 10, la primera de la partida mas
  nueva y su ronda mas alta); `test_sin_rondas_no_rompe` (`pct` None, listas
  vacias); `test_consultas_constantes` (`assertNumQueries(3)`);
  `test_api_lost_alive_responde_con_filtros`.
- `frontend/src/perdidasVivo.js` + `perdidasVivo.test.js` (vitest):
  `hayPerdidas(data)`, `filasPorLado(data)` (Ataque, Defensa, Total, con
  `poca: lost < MUESTRA_CORTE` de `muestra.js`), `enlaceDeRonda(fila)` ->
  `` `/partidas/${match_id}${anclaDeRonda(number)}` `` (reusa
  `anclaDeRonda` de `navegacionRondas.js`). Tests: sin datos; orden y
  etiquetas de lado; `poca`; el enlace de la ronda 0 es `#ronda-1`.
- `frontend/src/pages/Trends.jsx`: panel "Rondas perdidas sobreviviendo"
  justo debajo de "Rondas cortas y largas", con su propio
  `useApi('/rounds/lost-alive/', filters)`. Hint: "Rondas que tu equipo
  perdió con vos vivo al final, sobre todas tus rondas perdidas. En ataque
  suele ser tiempo agotado o defuse; en defensa, la bomba que entra. No dice
  si quedarte vivo estuvo bien o mal." Tabla por lado (Lado, Perdidas,
  Vivo, % vivo, aviso "pocas rondas" si `poca`), tabla por mapa (Mapa,
  Perdidas, Vivo, % vivo), y lista "Las más recientes" con `Link` a cada
  ronda (fecha, mapa, lado, "Ronda N"). Nota sin perdidas: "Con estos
  filtros no hay rondas perdidas."
- `frontend/e2e/humo.spec.js`: test "Tendencias muestra las rondas perdidas
  sobreviviendo": panel por `section.panel` + heading, numeros por lado
  contra `/api/rounds/lost-alive/` sobre `seed_demo`, el primer enlace de la
  lista apunta a `/partidas/<id>#ronda-<n>` de `recent[0]` y al hacer clic
  abre el detalle en esa ronda; consola limpia. Si `seed_demo` no tiene
  perdidas vivo (el Dev lo mira en una base temporal), el test afirma la
  nota y el 0 contra la API; no se cambia `seed_demo`.
- `docs/metricas.md`: fila **Rondas perdidas sobreviviendo** en la tabla de
  Tendencias, cerca de **Rondas cortas y largas**, con la regla de arriba y
  el corte de muestra de 30 rondas (`MUESTRA_CORTE`).

**Numero (statistical-analysis):** proporcion sobre las perdidas (no sobre
todas las rondas: si no, perder mas bajaria el numero), con el `n` a la
vista; el total es la suma de conteos, nunca promedio de los dos lados. Sin
umbral nuevo: reusa `MUESTRA_CORTE`.

**Orden:** tests Django en rojo -> `lost_alive` -> vista/URL -> vitest ->
helper -> panel -> e2e -> `metricas.md` -> `npm run build`.

**Puede romperse:** el e2e de Tendencias que cuente paneles por posicion;
`survived` con abandonos (`PLAYER_LEAVE`): quien se fue figura no vivo, como
en el resto de la app, sin cambio aca.

**Verificacion manual:** `seed_demo` + `runserver`, Tendencias: el panel,
y un clic en una ronda reciente abre el detalle en esa ronda.

Skills: no aplica (panel con precedentes en la misma pagina).
Skills del repo: statistical-analysis (proporcion sobre perdidas, total por conteos, corte reusado), testing-strategy (Django para la regla y el orden, vitest para el helper y el enlace, e2e para el panel y la navegacion).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261118T1211Z-cMNRUxv)

Quedo el diseno completo:

- `aggregates.lost_alive(**filters)` debajo de `by_round_length`, con
  `PERDIDAS_VIVO_RECIENTES = 10` y `PERDIDAS_VIVO_LADOS`. Tres consultas
  fijas sobre tus filas de `base_queryset` con `round__my_team_won=False`: un
  `aggregate` con `Count(..., filter=Q(...))` para total y cada lado (perdidas
  y perdidas con `survived`), un `values(*_MAPA).annotate(...)` por mapa con
  `_etiquetar` (orden: perdidas desc, despues mapa) y las 10 perdidas vivo
  mas recientes. Devuelve `total`, `sides` (Attack y Defense siempre, con
  ceros), `maps` y `recent` (`match_id`, `number`, `side`, `played_at`,
  `map`, `slug`, `map_id`); `pct` con `_pct`.
- `GET /api/rounds/lost-alive/` (`views.lost_alive`, junto a `trends`;
  url `lost-alive`).
- `frontend/src/perdidasVivo.js`: `hayPerdidas`, `filasPorLado` (Ataque,
  Defensa, Total con `orden` fijo y `poca` entre 1 y 29 perdidas, corte
  `MUESTRA_CORTE`), `enlaceDeRonda` con `anclaDeRonda` (`number` 0 ->
  `#ronda-1`) y `ETIQUETAS_LADO`.
- `Trends.jsx`: componente `PerdidasVivo` con su propio
  `useApi('/rounds/lost-alive/', filters)`, justo debajo de "Rondas cortas y
  largas": tabla por lado (Lado, Perdidas, Vivo, % vivo con "· pocas
  rondas"), "Por mapa" (Mapa, Perdidas, Vivo, % vivo), "Las más recientes"
  (fecha, mapa, lado y el enlace "Ronda N") y la nota de muestra chica; sin
  perdidas, "Con estos filtros no hay rondas perdidas."
- e2e "Tendencias muestra las rondas perdidas sobreviviendo": numeros por
  lado y total contra `/api/rounds/lost-alive/` (formateados a mano), suma
  por mapa = total, y el primer enlace de "Las más recientes" abre el
  detalle en esa ronda (`#ronda-N` y la pestaña activa `RN`).
- `docs/metricas.md`: fila **Rondas perdidas sobreviviendo** debajo de
  **Duracion de la ronda** y su corte en `## Muestra minima`.

Desvios menores del diseno:

- El hint dice "contigo vivo" y no "con vos vivo": la UI tutea en todas las
  paginas ("contigo" en Duelos y Compañeros), y la skill `ux-copy` pide el
  mismo termino en todos lados.
- Las recientes desempatan por `match_id` despues de `played_at` (dos
  partidas a la misma hora no cambian de orden entre consultas).
- La nota de muestra chica mira tambien la tabla por mapa (como Ventaja
  numerica tirada); el "· pocas rondas" va solo en la tabla por lado.
- Tests extra: `test_el_filtro_de_mapa_aplica` y
  `test_solo_rondas_ganadas_no_dan_perdidas`.

Criterios -> tests (`backend/tests/test_perdidas_vivo.py`, 11): (1)
`test_cuenta_perdidas_vivo_sobre_perdidas` (perdida vivo, perdida muerto,
ganada vivo y sin ganador vivo -> 2, 1, 50.0), `test_parte_por_lado`,
`test_una_ronda_sin_lado_cuenta_en_el_total_y_no_en_los_lados`,
`test_sin_rondas_no_rompe`, `test_solo_rondas_ganadas_no_dan_perdidas`;
(2) `test_por_mapa_con_version`, `test_el_filtro_de_lado_aplica`,
`test_el_filtro_de_mapa_aplica`; (3)
`test_las_recientes_van_de_la_mas_nueva_a_la_mas_vieja_con_tope_de_10`;
(4) `perdidasVivo.test.js` (4) y el e2e de Tendencias,
`test_api_lost_alive_responde_con_filtros` (`until=foo`, `page=-1`); (5)
fila en `metricas.md`. Ademas `test_consultas_constantes`
(`assertNumQueries(3)` con 1 y con 11 rondas).

TDD: los 11 tests Django en rojo antes del agregado (10 `AttributeError`
por `lost_alive`, 1 `404 != 200` por la ruta); el vitest en rojo antes de
`perdidasVivo.js` (`Failed to load url ./perdidasVivo.js`).

Mutaciones (codigo roto a mano y restaurado): las rondas sin ganador dentro
de las perdidas -> cae `test_cuenta_perdidas_vivo_sobre_perdidas`; el total
como suma de los dos lados (sin la fila sin lado) -> cae
`test_una_ronda_sin_lado_cuenta_en_el_total_y_no_en_los_lados`.

Sobre `seed_demo` (base del e2e): 87 rondas perdidas, todas en defensa, 12
vivo (13,8 %); por mapa Bank 30 (4), Club House 30 (3), Border 27 (5); 10
recientes, la primera la ronda 6 de la partida 29 (Bank).

Revision ciega: no disponible (esta sesion no tiene herramienta para lanzar
`omc-code-reviewer`). En su lugar, pasada propia con la lista de
`revision.md` sobre `git diff origin/dev...HEAD -- . ':(exclude)docs/backlog'`:
sin hallazgos (sin dependencias ni POST; calculado al consultar como
`by_round_length`, sin columna nueva; identificadores y comentarios sin
tildes, UI con tildes; sin `print` ni `console.log`; fila en `metricas.md`).
El Revisor hace la revision independiente.

Verificacion: `verificar.sh` VERDE cdd077c56 en 433s (1415 tests backend,
463 vitest, 123 e2e). Chunk inicial `index-*.js` 200,34 -> 200,38 kB;
`Trends-*.js` 36,05 -> 38,69 kB (diferido).

Verificacion manual sugerida: `seed_demo` + `runserver`, `/tendencias`: el
panel debajo de "Rondas cortas y largas" con Defensa 87 / 12 / 14 %, y un
clic en "Ronda 6" de la primera reciente abre la partida en R6.

Skills: no aplica (panel con precedentes en la misma pagina y en Ventaja numerica tirada).
Skills del repo: test-driven-development (rojo visto en Django y vitest),
testing-strategy (regla, orden y API en `TestCase`, helper y enlace en
vitest, panel y navegacion en e2e), statistical-analysis (proporcion sobre
las perdidas, total por conteos, `MUESTRA_CORTE` reusado), ux-copy (tuteo
"contigo" como el resto de la UI; nota vacia con que y por que),
modern-web-guidance (`guides/accessibility/accessibility.md`, "Lists and
tables": las tres tablas son datos con `th` por la `DataTable` existente y
el enlace dice a que ronda va); sql-queries no hizo falta (patron vecino
`thrown_advantage`, con `assertNumQueries`).
OMC: plan=— · revisión=no disponible (sin subagentes) · verificación=—

## Revision 2026-12-07 sobre db7d399

(revisor 20261207T1839Z-sf5dbine; la rama con `origin/dev` 0f3b42c
mergeado, sin conflictos)

Partida en verde: `verificar.sh` VERDE db7d39907 en 485s (1428 tests
backend, 467 vitest, 124 e2e).

Revision ciega (eje de estandares, prompt de `revision.md`) sobre
`git diff origin/dev...HEAD -- . ':(exclude)docs/backlog'` (9 archivos, +438):
los subagentes `omc-code-reviewer` no estaban disponibles en esta sesion (el
turno corre como subagente, sin herramienta para lanzar otro), asi que la
pasada la hizo el lider con la misma lista y la misma escala, antes de leer
`## Implementacion`. Tampoco hubo eje de intencion aparte (el diff pasa de
150 lineas): lo cubre la revision de la ficha de abajo, contra los criterios.
Seguridad: no aplica (solo un GET nuevo, sin `externo/`, `.rec`, rutas de
archivos, Electron ni dependencias).

Hallazgos: ninguno CRITICAL, HIGH, MEDIUM ni LOW confirmado. Lo que se miro y
se descarto, con su evidencia:

- `played_at.isoformat()` en las recientes no rompe: `Match.played_at` no
  admite nulo (`models.py:74`).
- La tabla por mapa agrupa por `(slug, map_id, map_name)` como `by_map` y
  `by_site`: mismo patron que el resto de las tablas por mapa, nada nuevo.
- El "% vivo" de la UI (`pct` de `ui.jsx`, `toFixed(0)`) y el del e2e (escrito
  a mano con `toFixed(0)`) redondean igual.
- El enlace va a `#ronda-N` con `anclaDeRonda` y no a `?ronda=` como dice el
  criterio 3: es el ancla que usan los demas enlaces a ronda (`records.js`,
  `ventajaTirada.js`) y la que pedia el Diseno. El texto del criterio quedo
  viejo; el comportamiento es el del resto de la app.
- Calculado al consultar sobre columnas que ya se guardan al importar
  (`survived`, `my_team_won`): es agregacion, como `by_round_length`; sin
  migracion ni `recompute`.
- Sin dependencias, sin POST, sin red; identificadores y comentarios sin
  tildes, UI con tildes; sin `print` ni `console.log`.

Criterios de aceptacion:

1. Agregado por lado y total sobre las perdidas, sin las de ganador nulo:
   `test_cuenta_perdidas_vivo_sobre_perdidas`, `test_parte_por_lado`,
   `test_una_ronda_sin_lado_cuenta_en_el_total_y_no_en_los_lados`. Cubierto.
2. Por mapa con version y filtros globales: `test_por_mapa_con_version`,
   `test_el_filtro_de_lado_aplica`, `test_el_filtro_de_mapa_aplica`. Cubierto.
3. Las 10 mas recientes con enlace a la ronda:
   `test_las_recientes_van_de_la_mas_nueva_a_la_mas_vieja_con_tope_de_10`,
   vitest del enlace y el clic del e2e. Cubierto (ver el ancla, arriba).
4. Panel en Tendencias con ayuda y e2e sobre `seed_demo` con los numeros de
   la API y consola limpia: e2e "Tendencias muestra las rondas perdidas
   sobreviviendo" (en verde arriba). Cubierto.
5. Fila en `docs/metricas.md`, mas su corte en `## Muestra minima`. Cubierto.

`archivos:`: el diff no toca nada fuera de la lista.

Tests de casos borde que agregue (pasan; no cambian codigo):
`test_a_igual_perdidas_los_mapas_van_por_nombre` (el comentario de
`test_por_mapa_con_version` decia el desempate por nombre pero no lo
afirmaba) y `test_un_companero_vivo_no_cuenta_como_tuyo` (las filas de los
demas jugadores de la ronda no entran: solo `is_me`).

Veredicto: aprobar -> `revisado`.

Skills: no aplica (Revisor: vara fija, `skills-del-repo.md`).
Skills del repo: omc (receta 2 con el prompt de `revision.md`, hecha por el lider: sin subagentes), verification-before-completion (el veredicto sale de `verificar.sh` en verde a la vista en este turno).
OMC: plan=— · revisión=no disponible (sin herramienta de subagentes; pasada propia con `revision.md`: 0 hallazgos) · verificación=—

### Rama roja contra dev (2026-12-07, P4)

(revisor 20261207T1839Z-sf5dbine, en la misma sesion, despues del veredicto)

Mientras corria esta revision entro a `dev` la ficha 79 (fe104a9, PR #144:
excluir una partida de los agregados). Con ese `dev` la rama mergea sin
conflicto, pero queda roja: la 79 suma
`backend/tests/test_excluir_partida.py`, que exige que toda ruta de
`replays/urls.py` este clasificada, y `lost-alive` no lo esta.

- Repro: `git checkout --detach origin/claude/equipo-dev/139-rondas-perdidas-sobreviviendo`,
  `git merge --no-commit --no-ff origin/dev` (fe104a9),
  `cd backend && ../.venv/bin/python manage.py test tests.test_excluir_partida`
  -> `FAIL: test_toda_ruta_esta_clasificada` (`AssertionError: Items in the
  first set but not the second: 'lost-alive'`); 1 de 20.
- Hallazgo [regla] HIGH `backend/tests/test_excluir_partida.py:67` (al
  mergear dev): la ruta nueva no entra a ningun grupo, y la regla nueva de
  `CLAUDE.md` ("Una partida excluida no cuenta en nada") pide que cada ruta
  compare contra la base sin la partida.
- Arreglo sugerido (Dev): `git merge origin/dev` en la rama, sumar
  `"lost-alive"` a `COMPARADAS` y `"lost-alive": "/api/rounds/lost-alive/"`
  al diccionario de rutas que captura el test (junto a `"trends"`, linea
  ~163), y correr `check.sh`. `lost_alive` ya sale de `base_queryset`, que en
  ese `dev` arranca de `rondas_contables()`, asi que no deberia hacer falta
  tocar el agregado; si `test_cada_get_agregado_da_lo_mismo_que_sin_la_partida`
  cae con la ruta sumada, el agregado si tiene que cambiar.

Veredicto queda en `corregir` por este punto: `con hallazgos`. El resto de
la revision de arriba sigue valiendo; la proxima revision mira solo el
merge con dev y este arreglo.

### Hallazgo del merge con dev corregido (2026-12-14)

(dev 20261214T2331Z-cbFs9gF)

- `git merge origin/dev` (9dffea2) sin conflictos.
- `backend/tests/test_excluir_partida.py` (fuera de `archivos:`: es el test
  que la 79 sumo y que el hallazgo pide tocar): `"lost-alive"` en
  `COMPARADAS` y `"lost-alive": "/api/rounds/lost-alive/"` en las rutas que
  se comparan con y sin la partida excluida. El agregado no cambio:
  `lost_alive` ya sale de `base_queryset` -> `rondas_contables()`, y
  `test_cada_get_agregado_da_lo_mismo_que_sin_la_partida` pasa con la ruta
  sumada. El rojo de antes lo dejo reproducido la Revision (1 de 20 en
  `test_toda_ruta_esta_clasificada`).
- `verificar.sh`: VERDE b59dd7208 (1451 tests backend, 467 vitest, 125 e2e).
  La primera corrida cayo en un e2e ajeno a esta ficha ("Operadores muestra
  si repites o cambias de operador": `request fallida /api/filters/
  net::ERR_ABORTED`, el flake de la ficha 148); solo pasa 4 de 4
  (`--repeat-each 4`) y la corrida completa con `--de-nuevo` quedo verde.
- Sin revision ciega aparte del delta (2 lineas de test): el diff completo
  ya tuvo la del 2026-12-07 sin hallazgos; la proxima revision mira solo el
  merge y este arreglo, como pidio el Revisor.

Skills: no aplica.
Skills del repo: verification-before-completion (verde a la vista en este turno), systematic-debugging (el rojo del e2e: causa en la request cortada al navegar, no en el cambio).
OMC: plan=— · revisión=— (delta de 2 lineas sobre un diff ya revisado) · verificación=—

## Revision 2026-12-21 sobre c9e37d8

(revisor 20261221T2020Z-crmpqE6)

Veredicto: aprobar -> `revisado`. El hallazgo HIGH del 2026-12-07
(`lost-alive` sin clasificar en `test_excluir_partida.py`) quedo corregido.

Base: `origin/dev` (8bbdb0c, con la 136) fusionado sin conflicto (c9e37d8);
`verificar.sh`: VERDE c9e37d856 en 237s (1454 tests backend, 472 vitest, 125 e2e).

Revision a ciegas en dos ejes (el diff pasa de 150 lineas; el tipo
`omc-code-reviewer` no existe en la sesion: fallback con su archivo de agente
y el prompt de `revision.md`). Seguridad: no aplica (un GET nuevo, sin
`externo/`, `.rec`, rutas de archivos, Electron ni dependencias).

- Estandares: aprobar, 2 LOW. Intencion (contra Que gana, Criterios y Fuera
  de alcance): aprobar, 2 LOW. Ambos corrieron `tests.test_perdidas_vivo`
  (13 OK) y `src/perdidasVivo.test.js` (4 OK).

Confirmados por el lider (leidos en el codigo):
- [formato] LOW `frontend/src/pages/Trends.jsx:1289`: la ayuda explica la
  derrota con vida en clave de Bomba ("tiempo agotado o defuse ... la bomba
  que entra"), pero `lost_alive` no filtra por modo y el `.rec` no distingue
  plant, defuse y tiempo. Arreglo: "En Bomba, en ataque suele ser..." o sacar
  la frase causal.
- [estilo] LOW `frontend/src/pages/Trends.jsx:1205`: el comentario habla de
  una celda "12 (14%)" que no existe (Vivo y % vivo son dos columnas).
  Arreglo: borrarlo o describir las dos columnas.
- [intencion] LOW `frontend/src/pages/Trends.jsx:1232`: la columna "Partida"
  muestra solo la fecha (`fechaCorta`); dos partidas del mismo dia y mapa se
  ven iguales (las separa el enlace). Arreglo: sumar la hora si otras listas
  la muestran.
- [test] LOW `frontend/e2e/humo.spec.js:155`: de la tabla por mapa el e2e
  solo cuenta filas; los numeros por mapa los cubre el test Django.
  Arreglo opcional: comparar la primera fila con `datos.maps[0]`.

Ficha: los 5 criterios con test o verificacion anotada (el ancla `#ronda-N`
en vez de `?ronda=` es la convencion de la app, ya anotada el 2026-12-07);
el diff solo sale de `archivos:` en `test_excluir_partida.py`, explicado en
la correccion del 2026-12-14; fila en `metricas.md`; identificadores sin
tildes, UI con tildes; sin `print` ni `console.log`.

Skills: no aplica.
Skills del repo: omc (receta 2: dos ejes a ciegas, 4 LOW confirmados), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=4 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre eb5ad41

(qa 20261222T0031Z-c9P6Dh3; la rama ya contiene `origin/dev` 8bbdb0c, `merge-tree` sin conflicto)

- `check.sh` completo: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --`
  -> VERDE eb5ad41fe en 271s (1454 tests backend, 472 vitest, 125 e2e).
- Base vacia (`SQLITE_PATH=<scratch>/vacia.sqlite3`, `migrate`, `runserver 8765`):
  `curl /api/rounds/lost-alive/` con `""`, `until=foo`, `page=-1`, `side=`, `map=`,
  `side=Attack`, `since=2099-01-01` -> todos 200, total 0/0 `pct: null`, lados en
  cero, `maps: []`, `recent: []`.
- Base sembrada con `factories.py` (script temporal, sin `.rec`): Bank `number` 1 ataque
  perdida vivo, 2 ataque perdida muerto, 3 defensa perdida vivo, 4 defensa
  ganada vivo, 5 defensa sin ganador vivo, 6 sin lado perdida vivo (un
  companero con la supervivencia opuesta en cada ronda); Club House, una hora
  despues: 1 defensa perdida muerto, 2 ataque perdida vivo.
  Recalculado a mano y comparado con la API (igual en los 5): total 6/4 66.7;
  ataque 3/2 66.7; defensa 2/1 50.0; Bank 4/3 75.0; Club House 2/1 50.0;
  recientes CH 2, Bank 6, 3, 1 (`number`). `side=Attack` -> 3/2, defensa 0/0 `null`,
  Bank 2/1, CH 1/1; `map=bank` -> 4/3; `gamemode=Hostage` -> todo en cero;
  `until=foo&page=-1` y `days=99999999999` -> 200 y como sin filtro.
- UI (Playwright, Chromium, script en el scratchpad, sobre esa base, `/tendencias`):
  panel con 3 tablas y 12 `th`, 4 enlaces "Ronda 3/7/4/2" (`number` + 1), "· pocas
  rondas" en las tres filas por lado (n < 30); el primer enlace se alcanza con
  Tab, foco visible (outline 1px), Enter abre `/partidas/2#ronda-3`; contraste
  minimo del texto del panel 5.71:1; consola sin errores.
  accessibility-review: 0 Critical, 0 Major en lo que agrega la ficha.
- Build: chunk inicial `index-*.js` 200,38 kB (200,34 antes de la ficha, +0,02 %);
  `Trends-*.js` 38,73 kB, diferido.
- validate-data sobre la fila de `metricas.md`: division por cero -> `pct` None
  (base vacia y defensa con `side=Attack`); proporcion de conteos, sin promedio
  de promedios (total 6/4 no es la media de 66.7 y 50.0); `n` a la vista en
  Perdidas; redondeo a 1 decimal en la API y a entero en la UI.
- Mutaciones (codigo roto a mano y restaurado; `git status` limpio despues):
  recientes por numero ascendente -> cae `test_las_recientes_...`; tope 11 -> cae
  el mismo; conteo vivo por lado sin el filtro de vivo -> caen
  `test_parte_por_lado` y `test_una_ronda_sin_lado_...`.
- Sin migracion, parser, `recompute`, Electron ni `.ps1`: no hay Verificar en el PC.
- Receta 3 (`omc-verifier`, por su archivo de agente en un subagente): PASS, los
  5 criterios VERIFIED; corrio `tests.test_perdidas_vivo tests.test_excluir_partida`
  (33 OK) y `vitest src/perdidasVivo.test.js` (4 OK). Puntos debiles, bajos: el
  e2e mira solo el primer enlace, y `seed_demo` no pierde rondas en ataque.

Los 4 LOW de la revision del 2026-12-21 no frenan: quedan para una ficha de pulido
si el PO lo ve.

Veredicto: `aprobado`.

Skills: no aplica.
Skills del repo: accessibility-review (teclado, nombre y rol, contraste 5.71:1: 0 Critical/Major), validate-data (division por cero, conteos y no promedios, n visible; 5 valores recalculados a mano), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
