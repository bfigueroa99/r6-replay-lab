# 146. Que mapas te tocan semana a semana

estado: aprobado
candado: release 2026-12-23T20:45Z
rama: claude/equipo-dev/146-que-mapas-te-tocan
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 3
fuente: ALCANCE.md E11
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_mapas_por_semana.py, backend/tests/test_excluir_partida.py, frontend/src/mapasPorSemana.js, frontend/src/mapasPorSemana.test.js, frontend/src/components/MapasPorSemana.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1732Z-r6it06, dev 20261223T1814Z-r6it11, revisor 20261223T1929Z-r6it14, dev 20261223T1928Z-r6it13, revisor 20261223T2005Z-r6it16, qa 20261223T2018Z-r6it17, release 20261223T2018Z-r6it17

## PR

## Que gana quien usa la app

En Tendencias, cuantas partidas jugaste en cada mapa por semana en las
ultimas 8 semanas, con tu winrate de partida al lado: ver como rota el pool,
que mapa te sale cada vez mas y si tus numeros de un mapa son de hace un mes.
Ninguna pantalla muestra hoy la frecuencia de un mapa en el tiempo.

## Criterios de aceptacion

- [x] Un agregado devuelve las ultimas 8 semanas ISO con partidas (desde la
      ultima partida filtrada hacia atras, no desde hoy) y, por mapa (por
      version, como Mapas), `matches` por semana y `matches`, `wins` y
      `winrate` de partida en esas 8 semanas. Test con partidas en tres
      semanas y dos mapas.
- [x] Las partidas sin resultado cuentan en `matches` y no en el winrate
      (como `match_result`). Test.
- [x] Los filtros globales aplican (tipo, modo, fechas, sesion; lado,
      operador y sitio se ignoran como en `match_queryset`). Test de tipo.
- [x] Panel en Tendencias: tabla mapa x semana con el conteo por celda (o
      grafico de barras apiladas, lo decide el diseno con `dataviz`) y el
      winrate al lado; sin partidas, un texto y no un error; e2e con
      `seed_demo` y la consola limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Comparar contra el pool oficial de la temporada (dato de Ubisoft).
- Winrate por semana de cada mapa (muestra demasiado chica por celda).

## Diseno

(arquitecto 20261223T1732Z-r6it06, sobre dev d4be7f9) Filtros duros: pasa (`Match.played_at`, `map_slug`, `map_id`,
`map_name`, `won`, ya guardados al importar; sin red, POST, dependencias, migracion ni `recompute`). Una forma obvia:
sin arena ni consenso.

**Premisas revisadas.** (1) `match_queryset` incluye las partidas excluidas, porque es el del listado de Partidas; aca
hay un numero, asi que va `match_queryset(**filters).filter(excluded=False)` (regla de `CLAUDE.md`). (2) «8 semanas con
partidas» no son 8 semanas seguidas: una semana sin jugar no ocupa columna. Se cumple el criterio y, si hay un hueco,
una nota lo dice, para que «lo jugue hace dos columnas» no se lea como «hace dos semanas». (3) Si con el lado o el
operador puestos no queda ninguna ronda, Tendencias entera muestra su aviso de siempre y el panel no se ve; no se toca.

**Regla** (va a `metricas.md`). Tus partidas no excluidas que pasan los filtros de partida (mapa, tipo, modo, fechas,
sesion); lado, operador y sitio se ignoran, porque a una partida no la eligen. Semana = lunes a domingo (ISO) segun la
hora de inicio guardada por el PC: una noche que cruza la medianoche del domingo queda en dos semanas. Se toman las 8
semanas mas recientes **con partidas** (`MAPAS_SEMANAS = 8`), contadas hacia atras desde tu ultima partida filtrada y
no desde hoy. Por version de mapa: partidas de cada semana, *Partidas* = su suma, *Con resultado* = las de `won` no
nulo, *Winrate* = ganadas / con resultado (empates e incompletas cuentan en Partidas y no en el winrate).

**Forma (tabla, no barras).** Hasta 20 y tantos mapas por 8 semanas, con casi todas las celdas entre 0 y 3: apilado
serian 20 colores imposibles de distinguir. En la tabla se lee el numero, y el 0 va atenuado para que se vea donde se
corta un mapa. Sin colores ni flecha de tendencia: con 1 a 3 partidas por semana una subida es azar del sorteo.

**Muestra (statistical-analysis).** El winrate lleva `*` y atenuado con menos de 10 partidas con resultado
(`MUESTRA_PARTIDAS` de `margen.js`, el corte que ya usan los otros winrates de partida): no se oculta. La frecuencia es
un conteo, no una estimacion, y no lleva aviso.

**Consultas (query-discipline).** Tres, fijas, y una sola si no hay partidas; probadas en un spike sobre `seed_demo`,
con `EXPLAIN QUERY PLAN`:
1. las semanas: `qs = match_queryset(**filters).filter(excluded=False).annotate(week=TruncWeek("played_at")).order_by()`
   y `qs.values_list("week", flat=True).distinct().order_by("-week")[:MAPAS_SEMANAS]`. Recorre `replays_match` entera
   (la semana es una funcion, no hay indice que sirva); con 3000 partidas las tres consultas juntas tardan 16 ms;
2. los conteos: `qs.filter(played_at__gte=<la semana mas vieja>).values("map_slug", "map_id", "week").annotate(...)` con
   `matches=Count("id")`, `wins=Count("id", filter=Q(won=True))` y `decided=Count("id", filter=Q(won__isnull=False))`.
   Entra por el indice de `played_at` y devuelve a lo mas mapas x 8 filas;
3. `etiquetas_de_mapas({slugs})`, para que la etiqueta sea la de Mapas («Consulate (Y10)»).
El `order_by()` vacio es obligatorio: `Match.Meta.ordering` meteria `played_at` en el `GROUP BY` y saldria una fila por
partida. Con `?session=` se suman las de `session_match_ids`, como en todo agregado.

**Archivos:**
- `aggregates.py`, debajo de `by_start_side_map`: `MAPAS_SEMANAS = 8` y `maps_by_week(**filters) -> dict` ->
  `{"weeks": [{"start": "2026-07-27", "matches": 10}, ...], "maps": [{"slug", "map_id", "map", "weeks": [10, 0],
  "matches", "decided", "wins", "winrate"}]}`. `weeks` de la mas vieja a la mas nueva; cada `maps[].weeks` va alineada
  con ella y con ceros. Orden de `maps`: `-matches`, `map`. Sin partidas, las dos listas vacias.
- `views.py`: `maps_weekly(request)` -> `_ok(agg.maps_by_week(**_filters(request)))`; `urls.py`: `maps/weekly/`,
  nombre `maps-weekly`. Endpoint propio y no una clave de `/api/trends/`, por lo mismo que `lost_alive`.
- `backend/tests/test_excluir_partida.py`: `maps-weekly` en `COMPARADAS` y su ruta en `_rutas()`. Sin lo primero falla
  `test_toda_ruta_esta_clasificada`; sin lo segundo la exclusion no se prueba.
- `backend/tests/test_mapas_por_semana.py` (`TestCase`, `make_match` con `played_at`, `map_name`, `map_id`, los puntos
  y un `index` distinto; `won=None` se pone despues con `save()`, la fabrica lo deduce del marcador):
  `test_cuenta_por_mapa_y_semana` (tres semanas y dos mapas; conteos, ceros y `weeks[].matches`);
  `test_domingo_a_la_noche_y_lunes_son_semanas_distintas` (2026-01-04 23:59 y 2026-01-05 00:00: semanas 2025-12-29 y
  2026-01-05, que ademas cruzan el año);
  `test_solo_las_ocho_semanas_mas_recientes_con_partidas` (10 semanas con un hueco en el medio: salen 8, la partida de
  la novena no suma en `matches`);
  `test_se_cuenta_desde_la_ultima_partida_y_no_desde_hoy` (partidas de 2024);
  `test_una_partida_sin_resultado_cuenta_y_no_entra_al_winrate` (ganada, perdida y `won=None`: 3, 2, 1, 50.0; un mapa
  con una sola sin resultado: `winrate` nulo);
  `test_dos_versiones_del_mismo_mapa_no_se_mezclan` (mismo slug, dos `map_id`);
  `test_el_tipo_de_partida_filtra_y_corre_la_ventana` (con `match_type` las semanas salen de las filtradas);
  `test_el_lado_el_operador_y_el_sitio_se_ignoran`; `test_una_partida_excluida_no_cuenta`;
  `test_sin_partidas_da_listas_vacias`; `test_consultas_constantes` (`assertNumQueries(3)` con 1 y con 12 partidas);
  `test_api_maps_weekly` (200, claves, y 200 con `until=foo`).
- `frontend/src/mapasPorSemana.js`: `columnasDeSemana(weeks)` -> `[{key: "s0", label: "27-07", help: "Semana del lunes
  27-07-2026: 10 partidas"}]` («1 partida» en singular; fecha con `fechaCorta` de `ultimaVez.js`, y la etiqueta son sus
  5 primeros caracteres); `filasMapasPorSemana(data)` -> cada mapa con `clave` (`slug-map_id`), `s0..s7` y `poca`
  (`decided > 0 && decided < MUESTRA_PARTIDAS`), `[]` sin datos; `hayHuecos(weeks)` -> si dos semanas vecinas distan mas de 7 dias (comparar en
  UTC, `Date.UTC`: con la hora local el cambio de horario da 6,96 o 7,04 dias). Vitest en `mapasPorSemana.test.js`:
  etiquetas y singular, filas alineadas y claves unicas con dos versiones, `poca` en 9 y no en 10 ni en 0, huecos con y
  sin salto y con el cambio de año.
- `frontend/src/components/MapasPorSemana.jsx`: `useApi('/maps/weekly/', filters)` con `ErrorBox` y `Loading`, como
  `EstadoAlMatar.jsx`. `Panel` «Qué mapas te tocan», hint: «Tus partidas en cada mapa, semana a semana, en las últimas
  8 semanas en que jugaste. Cada columna es una semana y lleva la fecha de su lunes. El lado, el operador y el sitio no
  cambian esta tabla: una partida tiene los dos lados.». `DataTable`: Mapa (`map`, `left`), Partidas, una columna por
  semana (el 0 en `<span className="dim">0</span>`; el CSV ya baja el numero de la clave), Con resultado (`decided`,
  `help`: «Partidas ganadas o perdidas. Un empate o una incompleta no entra al winrate.»), Winrate (`pct` y el `*` de
  `muestra-chica` como en `Teammates.jsx`, `title` «Menos de 10 partidas con resultado»). `initialSort` `matches`
  descendente, `rowKey` `clave`, `csvName` `mapas-por-semana`. Notas al pie: si alguna es `poca`, «* menos de 10
  partidas con resultado: el winrate puede ser varianza.»; si `hayHuecos`, «Hay semanas en que no jugaste: no tienen
  columna.». Sin filas: «No hay partidas con estos filtros.».
- `frontend/src/pages/Trends.jsx`: el import y `<MapasPorSemana filters={filters} />` justo despues del panel «Por
  partida» y antes de `<PuestoEnElLobby />`.
- `frontend/e2e/humo.spec.js`: `Tendencias muestra qué mapas te tocan por semana`: encabezados y filas contra
  `/api/maps/weekly/` (con `seed_demo`: 27-07 y 03-08; Bank 10 = 0 + 10, Club House 10 = 10 + 0, Border 9 = 0 + 9, 100 %
  y sin nota de huecos; `*` solo en Border), y consola limpia.
- `docs/metricas.md`: seccion `## Mapas por semana` despues de `## Modo de juego`, con la fila **Qué mapas te tocan** y
  la regla de arriba, y en `## Muestra minima` «Qué mapas te tocan (winrate) | 10 partidas con resultado por mapa
  (`MUESTRA_PARTIDAS`): no se oculta, se avisa con * |».

**Orden:** tests Django en rojo -> agregado -> vista, ruta y clasificacion -> vitest en rojo -> helper -> componente ->
e2e -> `metricas.md`.

**Puede romperse:** `TruncWeek` devuelve un `datetime` a medianoche (no `date`): `.date().isoformat()` al armar `start`,
y se compara como `datetime` en la consulta 2. Un e2e que busque «Bank», «Border» o «Partidas» en toda la pagina de
Tendencias encontraria uno mas: el nuevo busca dentro de su panel, y los viejos se corren enteros. La 145 y la 157 tocan
otros paneles de `Trends.jsx`, y la 157 agrega otra ruta en `urls.py` y en `COMPARADAS` (como hizo la 143, ya en dev):
contexto, no logica; no frena.

**Verificacion manual:** `seed_demo` + `runserver`, `/tendencias`: «Qué mapas te tocan» con dos semanas y tres mapas,
Club House solo en la primera. En el PC, con la base real: la suma de Partidas tiene que ser la del listado de Partidas
filtrado desde el lunes de la primera columna, menos las excluidas.

Skills: no aplica (agregado, endpoint y panel con precedente `lost_alive` y `by_losing_streak`).
Skills del repo: statistical-analysis (denominador = partidas con resultado; conteos sumados; `n` a la vista; 10 avisan y no ocultan; sin tendencia por fila), testing-strategy (regla, bordes y API en `TestCase`; etiquetas, muestra y huecos en vitest; tabla en e2e), dataviz no aplica (tabla, sin grafico).
Skill de turno (skillsf99): query-discipline (plan leido con `EXPLAIN QUERY PLAN`, resultado acotado a 8 semanas, sin N+1, `order_by()` vacio).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T1814Z-r6it11, sobre dev 9757e7de) El diseno completo: `maps_by_week` y `MAPAS_SEMANAS` antes de
`trend_by_day`, `/api/maps/weekly/`, `mapasPorSemana.js`, `MapasPorSemana.jsx`, el panel entre «Por partida» y «Puesto en el
lobby», el e2e y las dos filas de `metricas.md`. Sin migracion ni `recompute`.

**Criterio -> test** (`test_mapas_por_semana.py` salvo aviso):
- 8 semanas desde la ultima partida, por version: `test_cuenta_por_mapa_y_semana`,
  `test_solo_las_ocho_semanas_mas_recientes_con_partidas`, `test_se_cuenta_desde_la_ultima_partida_y_no_desde_hoy`,
  `test_domingo_a_la_noche_y_lunes_son_semanas_distintas`, `test_dos_versiones_del_mismo_mapa_no_se_mezclan`.
- Sin resultado: `test_una_partida_sin_resultado_cuenta_y_no_entra_al_winrate`,
  `test_el_winrate_junta_las_semanas_y_no_promedia`.
- Filtros: `test_el_tipo_de_partida_filtra_y_corre_la_ventana`, `test_el_lado_el_operador_y_el_sitio_se_ignoran`,
  `test_una_partida_excluida_no_cuenta` y `maps-weekly` en `test_excluir_partida.py`.
- Panel: e2e «Tendencias muestra qué mapas te tocan por semana» (titulos, todas las celdas, filtros, consola),
  `test_sin_partidas_da_listas_vacias`, `test_consultas_constantes` (3), `test_api_maps_weekly` y 10 de vitest.

**Desvios:** (1) sin el `order_by()` vacio que el diseno daba por obligatorio: desde Django 3.1 `Meta.ordering` no entra en el
`GROUP BY` (visto en el SQL: `GROUP BY 1, 2`) y quitarlo no movia ningun test. (2) El cero y el winrate chico se atenuan con
`var(--muted)` en linea: `.dim` solo tiene regla para `td`. (3) Dos tests de mas:
`test_a_igual_partidas_ordena_por_nombre` y `test_un_nombre_viejo_no_parte_la_fila` (el LOW de la revision de la 157).

**TDD:** en rojo antes del codigo: 14 errores sin `maps_by_week`, 404 en la ruta y vitest sin `mapasPorSemana.js`. El e2e se
escribio con el panel ya hecho: no se vio en rojo. Ocho mutaciones del agregado: caian seis; de las otras dos, una llevo a
quitar el `order_by()` y la otra (agrupar por `map_name`) a que su test mire tambien `weeks`: ahora cae.

**Comprobado aparte:** recuento propio en Python sobre `seed_demo` mas 120 partidas al azar (con excluidas, sin resultado y un
hueco): igual en 8 mapas por 8 semanas. Con 8 columnas la tabla entra sin scroll a 1280; a 390 se desplaza dentro de su caja,
enfocable con teclado. Vitest tambien en verde con `TZ` de Santiago y de Madrid.

`verificar.sh`: VERDE 5bf4acedf (1559 tests backend, 549 vitest, 179 e2e), y VERDE 5d27a08c1 (1570, 553, 180) con `origin/dev`
ef0fb04b fusionado, que trae la 157: conflicto de contexto en cinco archivos, resuelto dejando los dos bloques. Despues solo
cambio esta ficha.

Skills: no aplica (agregado, endpoint y panel con precedente).
Skills del repo: test-driven-development (rojo visto, arriba), modern-web-guidance (`responsive-table`: sin cambios, `DataTable` ya trae encabezados y caja desplazable), ux-copy (sin cambios: los textos del diseno usan las palabras de los paneles vecinos), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

### Hallazgo corregido 2026-12-23

(dev 20261223T1928Z-r6it13, con `origin/dev` d4cb563f fusionado, que trae la 145) El MEDIUM de la revision sobre 5513c15cd. La
nota dice «Entre estas columnas hay semanas sin partidas con estos filtros.» y el hint, «las últimas 8 semanas que tienen
partidas con estos filtros»; `metricas.md`, igual. Son ciertas con filtros y sin ellos. Solo textos: ni el agregado ni
`hayHuecos` cambian. El e2e «Tendencias muestra qué mapas te tocan por semana» mira ahora la nota con `?map=bank` y un
hueco (el seed no los tiene: se agrega una semana a la respuesta, como ya hacen `modo-de-juego` y `consola`), y que el
panel no diga «jugaste». Visto en rojo antes del arreglo.

`verificar.sh`: VERDE e1f0d0b5e (1583 tests backend, 556 vitest, 181 e2e). Despues solo cambio esta ficha.

Skills del repo: test-driven-development (rojo visto: la nota nueva no aparecia), ux-copy (nombra los filtros, como los estados vacios vecinos), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md` sobre el arreglo, sin subagente) · verificación=—

## Revision

### Revision 2026-12-23 sobre 5513c15cd

(revisor 20261223T1929Z-r6it14, a ciegas del diseno; pasada propia con `revision.md`, sin subagente)

- [bug] [MEDIUM] frontend/src/components/MapasPorSemana.jsx:65
  Que pasa: con un filtro de mapa, tipo o modo, la nota dice «Hay semanas en que no jugaste: no tienen columna.» aunque
  hayas jugado todas: las semanas salen de las partidas filtradas, y las que faltan son semanas sin partidas *con esos
  filtros*.
  Como reproducirlo: `seed_demo` mas 12 semanas seguidas con partidas de Villa (desde 2026-05-04) y Oregon solo en la
  1, la 6 y la 12. `/tendencias` no muestra la nota; `/tendencias?map=oregon` muestra las columnas 04-05, 08-06 y 20-07 y
  la nota, y en esas semanas intermedias hay partidas. Visto en Chromium.
  Arreglo sugerido: una frase cierta con y sin filtros, p. ej. «Hay semanas sin partidas con estos filtros: no tienen
  columna.»; lo mismo en el hint del panel («en las últimas 8 semanas en que jugaste») y en la frase de la nota de la
  fila de `metricas.md`. Que un test lo mire con un filtro de mapa puesto: hoy la nota solo se prueba ausente en el e2e.

Veredicto: corregir, por ese hallazgo. No es HIGH (los numeros estan bien), pero es una afirmacion falsa sobre el
historial en el uso normal del filtro, y el arreglo son textos.

**Lo demas, sin hallazgos:**
- Criterios 1 a 3: cubiertos por sus tests. Recuento propio en Python sobre `seed_demo` mas esas 12 semanas (con excluidas
  y sin resultado): igual a la API sin filtro, con `map=oregon` y con `map=villa`, en semanas, celdas, con resultado y
  ganadas. Criterio 4: tabla, winrate, texto sin partidas, e2e y fila de `metricas.md`; falla solo la nota de arriba.
- Mutaciones del agregado: 7 de 8 caian. Sobrevivia `played_at__gt` por `__gte` (una partida del lunes a las 00:00 de la
  semana mas vieja): agregado `test_un_lunes_a_las_cero_horas_entra_en_la_semana_mas_vieja`, que la hace caer.
- Consultas (django-patterns): 3 fijas, sin N+1; la de los conteos entra por el indice de `played_at` y la de etiquetas
  por el de `map_slug`. Sin indice nuevo que haga falta.
- En Chromium: `?session=0`, `?until=foo` y filtrar con la tabla ordenada por una semana que desaparece: sin error y con la
  consola limpia.

`verificar.sh`: VERDE 5513c15cd (1571 tests backend, 553 vitest, 180 e2e), con `origin/dev` ef0fb04b dentro.

Skills: no aplica.
Skills del repo: verification-before-completion (verde y repro a la vista en este turno). Skill de turno: django-patterns.
OMC: plan=— · revisión=1 hallazgo (0 arreglados; pasada propia) · verificación=—

### Revision 2026-12-23 sobre 1c8c8b66 (segunda pasada)

(revisor 20261223T2005Z-r6it16; pasada propia con `revision.md`, sin subagente, con `origin/dev` d2b5174e fusionado, que trae la 144)

Sin hallazgos. El MEDIUM de la primera pasada esta corregido: la nota, el hint y la fila de `metricas.md` hablan de semanas sin
partidas *con esos filtros*, cierto con y sin mapa elegido, y el e2e mira la nota con `?map=bank` y un hueco (la semana que lo
abre se agrega a la respuesta, porque el seed no tiene huecos).

- Numeros (validate-data): recuento propio en Python, sin el ORM para agrupar, sobre `seed_demo` mas 260 partidas al azar en 13
  semanas con huecos (excluidas, sin resultado, dos versiones de Consulate, dos tipos). Igual a la API en semanas, celdas, con
  resultado, ganadas y winrate con nueve combinaciones: sin filtro, mapa, tipo, tipo y mapa, fechas, dos sesiones, y lado con
  operador (que no cambian nada).
- Subtotales: la suma de las celdas da Partidas y la de los mapas da el total de cada semana. Cruce con el listado de Partidas
  desde el lunes de la primera columna: 170, de ellas 145 sin excluir, y el panel suma 145.
- El winrate sale de los conteos sumados, no de promediar semanas; el denominador esta a la vista (*Con resultado*) y menos de
  10 se avisa. Sin ninguna con resultado no hay porcentaje ni `*`.
- Criterios 1 a 4 cubiertos. El diff no sale de `archivos:`; identificadores sin tildes y textos con tildes.

Veredicto: aprobar.

`verificar.sh`: VERDE 1c8c8b66e (1596 tests backend, 563 vitest, 182 e2e). Despues solo cambio esta ficha.

Skills: no aplica.
Skills del repo: verification-before-completion (verde y recuento a la vista en este turno). Skill de turno: validate-data.
OMC: plan=— · revisión=0 hallazgos (pasada propia) · verificación=—

## QA

### QA 2026-12-23 sobre 1d5b5255

(qa 20261223T2018Z-r6it17; pasada propia, sin subagente)

`verificar.sh`: VERDE 1d5b52559 (1596 tests backend, 563 vitest, 182 e2e), con `origin/dev` d2b5174e dentro.

**Bases:** una vacia y otra con `seed_demo` mas 77 partidas de `tests/factories.py` en 10 semanas con tres huecos (excluidas,
sin resultado, sin rondas, de una ronda, dos versiones de Consulate, dos tipos), con `runserver`.

- **8 semanas, por version:** recuento propio con `sqlite3` y fechas ISO de Python, sin el ORM, igual a la API en semanas,
  celdas, con resultado, ganadas y winrate: sin filtro, `match_type=Ranked`, `map=villa` y `map=consulate` con Unranked. A
  mano: Oregon 2+3+2+1+1+1+0+2 = 12, 8 con resultado, 4 ganadas, 50 %; Bank 1 de 4, 25 %.
- **Sin resultado:** Villa tiene 5 partidas y 1 con resultado: 100 % con `*`, no 20 %.
- **Filtros:** 19 consultas en cada base (`until=foo`, `since=2026-13-40`, `session=999` y `abc`, `map=%00`,
  `days=99999999999` y `-1`, `page=-1`, fechas extremas): todo 200, ningun 500 en el log. Lado, operador y sitio no cambian
  nada; `Ranked` baja de 45 a 26. `trends`, `matches`, `rounds/by-site` y `overview`, 200.
- **Panel:** en Chromium a 1280, 640, 375 y 320 px, consola limpia. Con la base vacia de partidas en la respuesta dice «No hay
  partidas con estos filtros.»; con un 500 falla solo este panel y los otros 22 siguen. Ordenar por una semana y filtrar
  despues no rompe la tabla. El CSV trae las fechas como titulos y los ceros.
- **Mutaciones:** winrate sobre el total, sin `excluded=False` y semanas en orden inverso: las tres con tests en rojo.
- **Bundle:** el chunk inicial no crece (204,48 kB); Tendencias, 41,17 -> 43,27 kB (+5 %), y es perezoso.

Accesibilidad: 0 Critical, 0 Major. Contraste minimo 5,71:1 (el cero atenuado); encabezados con Enter y Espacio, `aria-sort`,
foco visible; la caja con scroll es una region con nombre y foco; botones de 29 px o mas. La pagina se desplaza de costado
en el telefono (843 px) con y sin este panel: es la idea T13. Critica de diseño: a 375 px solo se ve la columna Mapa, y al
desplazar se pierde de que mapa es cada fila; pasa en toda tabla ancha y va como idea a `ALCANCE.md`.

Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (1 idea), validate-data (listo: 4 consultas
iguales, 2 filas a mano, tasa con su `n` a la vista), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia)

## Para el humano

(nada)
