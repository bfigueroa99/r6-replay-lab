# 157. Winrate por mapa y sitio, por lado, a la vista

estado: aprobado
candado: release 2026-12-23T18:45Z
rama: claude/equipo-dev/157-winrate-por-sitio-a-la-vista
tipo: funcionalidad
epica: paridad-referencia
area: fullstack
prioridad: 2
fuente: ALCANCE.md R7 (Investigador 20261221T2046Z-crmpqE6, aurelix.app/features); `aggregates.by_site` ya existe y solo lo usan el Coach y el CSV desde que se retiro la pagina de mapas (096fd52)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_mapa_y_sitio.py, backend/tests/test_excluir_partida.py, frontend/src/mapaYSitio.js, frontend/src/mapaYSitio.test.js, frontend/src/components/MapaYSitio.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261222T1331Z-ci46UgC, arquitecto 20261223T1646Z-r6it01, dev 20261223T1717Z-r6it05, revisor 20261223T1814Z-r6it11, qa 20261223T1800Z-r6it09

## PR

## Que gana quien usa la app

Ver en una tabla, por mapa (con su version) y sitio, cuantas rondas jugaste, cuantas ganaste y tu winrate, separado en ataque y defensa: saber en que sitio de que mapa pierdes mas, que es lo primero que muestra la referencia. Hoy ese numero lo calcula la app pero no lo muestra ninguna pagina.

## Criterios de aceptacion

- [x] Un panel «Por mapa y sitio» en Tendencias (decision reversible del PO: ver `## Para el humano`) con una fila por mapa (etiqueta de version como el resto de las pantallas, ficha 74), sitio y lado: rondas, ganadas, perdidas y winrate; ordenable como las demas tablas (`DataTable`).
- [x] El numero sale de `by_site` (o de una variante que agrega el lado, `round__my_side`), calculado sobre las filas ya importadas, sin columnas nuevas ni migracion; respeta los filtros globales (fecha, mapa, tipo de partida, lado, operador, excluidas) igual que el CSV `sitios`. Test de backend con un fixture de dos sitios y dos lados que fije rondas, ganadas y winrate de cada fila.
- [x] Las rondas sin sitio (`site` vacio) no aparecen, y una ronda sin ganador cuenta como dice `docs/metricas.md` para el winrate de ronda; si la regla existente es otra, se usa la existente y se anota.
- [x] Muestra minima: las filas con menos rondas que la minima de mapa de `metricas.md` se ven atenuadas o se esconden con el mismo criterio que ya usa la app para mapas; estado vacio con el texto de `textoSinFilas`.
- [x] Fila en `docs/metricas.md` si el winrate por sitio y lado no la tiene todavia; e2e que abra Tendencias con `seed_demo` y vea al menos una fila con su sitio y su lado.

## Fuera de alcance

- Mostrar el winrate historico del sitio en el detalle de partida (idea R8 de `ALCANCE.md`).
- Cambiar el panel «Por sitio» de Operadores (operador contra el resto en ese sitio, ficha 93) o las señales del Coach que usan `by_site`.
- Mapas de calor o posiciones: el `.rec` no las trae.

## Diseno

(arquitecto 20261223T1646Z-r6it01, sobre dev 2a90e19) Filtros duros: pasa (`Match.map_*`, `Round.site`, `Round.my_side`,
`Round.my_team_won`, `RoundPlayer.won`, ya guardados al importar; sin red, POST, dependencias, migracion ni
`recompute`). Una forma obvia: sin arena ni consenso.

**Premisa revisada.** `by_site` agrupa mapa y sitio sin lado; lo usan el CSV `sites` (`export.py:24`) y el Coach
(`coach.py:472`). Agregarle el lado cambiaria las filas de los dos, asi que va una funcion vecina y `by_site` no se
toca. «Por sitio» de Operadores es otra cosa (operador contra el resto en ese sitio).

**Regla** (va a `metricas.md`). Tus rondas filtradas con sitio y con lado, agrupadas por version de mapa
(`_MAPA`), `round__site` y `round__my_side`. `rounds` = todas; `rounds_won` = `won=True`; `rounds_lost` =
`round__my_team_won=False`; `winrate` = `rounds_won / rounds`. Es la regla de `by_site` y `by_map`, para que el numero
sea el mismo que el del CSV: una ronda sin ganador cuenta en Rondas, baja el winrate y no sale ni en Ganadas ni en
Perdidas (las dos suman menos que Rondas, y se ve). Sumar los dos lados de un sitio da la fila del CSV, salvo las
rondas sin lado.

**Muestra.** Marca `*` y atenuada con menos de 15 rondas (`MAPA_SITIO_MIN_RONDAS = 15`, el minimo de Mapa de
`metricas.md`, como pide la ficha): no se oculta, porque una lista de sitios incompleta parece un error de
importacion. Con 15 rondas un 50 % todavia se mueve ±13 puntos (un error estandar): la nota lo dice como varianza.
Sin color ni veredicto por fila: eso pediria una referencia por lado (idea nueva, no de esta ficha).

**Archivos:**
- `aggregates.py`, debajo de `by_site`: `by_site_side(**filters) -> dict` ->
  `{"min_rounds": 15, "rows": [{"slug", "map_id", "map", "site", "side", "rounds", "rounds_won", "rounds_lost",
  "winrate", "low_sample"}]}`. Consulta propia (`values(*_MAPA, "round__site", "round__my_side").annotate(...)`)
  y no `group_by`: este trae todas las columnas de `AGGREGATES`, que la tabla no usa, y el rating pide otra consulta. Etiqueta con
  `_etiquetar`. Orden: `-rounds`, `map`, `site`, `side`. Una sola consulta.
- `views.py`: `sites_by_side(request)` -> `_ok(agg.by_site_side(**_filters(request)))`; `urls.py`:
  `rounds/by-site/`, nombre `rounds-by-site`, al lado de `rounds/lost-alive/`. Endpoint propio y no una clave de
  `/api/trends/`: ese payload ya es grande (mismo motivo que `lost_alive`).
- `test_excluir_partida.py`: `rounds-by-site` en `COMPARADAS` y su ruta en `_rutas()`. Sin eso
  `test_toda_ruta_esta_clasificada` falla.
- `backend/tests/test_mapa_y_sitio.py` (`TestCase`, `factories.py`):
  `test_una_fila_por_mapa_sitio_y_lado` (sitio A 3 en ataque con 2 ganadas y 2 en defensa con 0; sitio B 1 en ataque
  ganada -> 3/2/1 66.7, 2/0/2 0.0, 1/1/0 100.0);
  `test_los_dos_lados_suman_la_fila_del_csv` (contra `by_site`, `rounds` y `rounds_won`);
  `test_una_ronda_sin_ganador_cuenta_en_rondas_y_no_en_perdidas` (`make_round(won=None)` con
  `make_round_player(won=False)`);
  `test_sin_sitio_o_sin_lado_no_sale`;
  `test_dos_versiones_del_mismo_mapa_no_se_mezclan` (dos `map_id`, mismo slug);
  `test_muestra_chica_en_el_borde` (14 si, 15 no);
  `test_los_filtros_globales_aplican` (lado y mapa); `test_sin_rondas_da_lista_vacia`;
  `test_consultas_constantes` (`assertNumQueries(1)` con 1 y con 6 rondas); `test_api_rounds_by_site`.
- `frontend/src/mapaYSitio.js`: `filasMapaYSitio(data)` -> filas con `orden` (el de la API) y `clave`
  (`slug-map_id-site-side`), `[]` sin datos; `textoSinSitios()` -> «Ninguna ronda con sitio conocido con estos
  filtros.» (`textoSinFilas` de `operadorSitio.js` habla de operadores: no sirve). Vitest: sin datos, orden y claves
  unicas para un sitio con los dos lados.
- `frontend/src/components/MapaYSitio.jsx`: `useApi('/rounds/by-site/', filters)` con `ErrorBox` y `Loading`, como
  `PerdidasVivo` de `Trends.jsx`. `Panel` «Por mapa y sitio», hint: «Tus rondas en cada sitio, por lado. El winrate
  de un lado se compara con otros sitios del mismo lado, no con el otro lado.». `DataTable`: Mapa (`map`, `left`),
  Sitio (`site`, `left`, `wrap`), Lado (`SideChip`, con `csv`), Rondas, Ganadas, Perdidas, Winrate (`pct` y el `*`
  de `muestra-chica` como en `Teammates.jsx:294`, `title` «Menos de 15 rondas»; el 15 sale de `min_rounds`).
  `initialSort` `rounds` descendente, `csvName` `por-mapa-y-sitio`, nota al pie si alguna fila es chica: «* menos de
  15 rondas: el winrate puede ser varianza.».
- `frontend/src/pages/Trends.jsx`: solo el import y `<MapaYSitio filters={filters} />` justo antes de
  `<PerdidasVivo filters={filters} />` (linea 1079).
- `frontend/e2e/humo.spec.js`: `Tendencias muestra el winrate por mapa y sitio`: filas = `rows` de la API (14 con
  `seed_demo`), la primera con sus cinco numeros (Club House, B Church, B Arsenal Room, Ataque, 23, 23, 0, 100 %);
  5 filas con `*` (12, 13, 13, 2 y 2 rondas); con `?side=Defense` en la URL ninguna fila dice Ataque; consola limpia.
- `docs/metricas.md`: fila **Por mapa y sitio** en `## Cortes` con la regla de arriba, y en `## Muestra minima`
  «Por mapa y sitio | 15 rondas por fila (`MAPA_SITIO_MIN_RONDAS`): no se oculta, se avisa con * |».

**Orden:** tests Django en rojo -> agregado -> ruta y clasificacion -> vitest -> helper -> componente -> e2e ->
`metricas.md`.

**Puede romperse:** la nota de `metricas.md` y el e2e fijan numeros de `seed_demo`. La 143 (`revisado`) agrega otra
ruta en `urls.py` y en `COMPARADAS`: conflicto de contexto si entra antes, no de logica; no frena. La 145 toca otro
panel de `Trends.jsx`.

**Verificacion manual:** `seed_demo` + `runserver`, `/tendencias`: «Por mapa y sitio» con 14 filas; ordenar por
Winrate de menor a mayor deja arriba los sitios de defensa (0 % en la demo). En el PC: que la suma de Rondas de un mapa sea la del CSV
`mapas` menos las rondas sin sitio.

Skills: no aplica (agregado, endpoint y panel con precedente `lost_alive` / `PerdidasVivo`).
Skills del repo: statistical-analysis (denominador = todas las rondas del grupo, igual que el CSV; conteos sumados; `n` a la vista; 15 rondas avisan y no ocultan), testing-strategy (regla y API en `TestCase`, orden y claves en vitest, tabla y filtro en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T1717Z-r6it05, sobre dev aa18821) El diseno completo: `by_site_side` y `MAPA_SITIO_MIN_RONDAS` debajo
de `by_site` (que no se toca), `/api/rounds/by-site/`, `mapaYSitio.js`, `MapaYSitio.jsx`, el panel antes de
*Rondas perdidas sobreviviendo*, el e2e y las dos filas de `metricas.md`. Sin migracion ni `recompute`.

**Criterio -> test** (`test_mapa_y_sitio.py` salvo aviso):
- Tabla por mapa, sitio y lado: `test_una_fila_por_mapa_sitio_y_lado`,
  `test_dos_versiones_del_mismo_mapa_no_se_mezclan`, `test_a_igual_rondas_ordena_por_mapa_sitio_y_lado`; e2e
  «Tendencias muestra el winrate por mapa y sitio» (todas las celdas contra la API).
- Numero de `by_site` y filtros: `test_los_dos_lados_suman_la_fila_del_csv`, `test_los_filtros_globales_aplican`,
  `test_consultas_constantes` (1), `test_api_rounds_by_site`; excluidas: `rounds-by-site` en `test_excluir_partida.py`.
- Sin sitio y sin ganador: `test_sin_sitio_o_sin_lado_no_sale`,
  `test_una_ronda_sin_ganador_cuenta_en_rondas_y_no_en_perdidas`.
- Muestra minima y vacio: `test_muestra_chica_en_el_borde` (14 y 15), `test_sin_rondas_da_lista_vacia`, vitest y e2e.

**Desvios:** (1) sin `orden` en las filas: la tabla abre por Rondas descendente y el orden es estable, asi que los
empates quedan como los manda la API y la flecha se ve. (2) El texto vacio va en el componente (una frase fija), sin
`textoSinSitios`; en su lugar el helper trae `hayMuestraChica`. (3) La celda chica se atenua con `var(--muted)`: la
clase `dim` solo tiene regla para `td`, en un `span` no hace nada.

**TDD:** en rojo antes del codigo: `by_site_side` inexistente (10 errores), 404 en `/api/rounds/by-site/`, la ruta sin
clasificar, y vitest sin `mapaYSitio.js`. Cinco mutaciones: cuatro caian; la del orden sobrevivia (el `GROUP BY` ya
devolvia ese orden) y el test ahora usa un slug que no sigue al nombre: cae.

**Comprobado aparte:** `seed_demo`: 14 filas que suman las 203 rondas, 5 con `*`; primera, Club House, B Church, B
Arsenal Room, Ataque, 23 / 23 / 0. CSV con «Ataque» y «Defensa». A 375 px la tabla se desplaza en su caja; la pagina
desborda 468 px igual con el panel y sin el (idea T13, de antes).

`verificar.sh`: VERDE f00ae37f6 (1541 tests backend, 532 vitest, 170 e2e).

Skill de turno (skillsf99): data-visualization: tabla y no barras (se busca un sitio y hay 14 filas o mas), orden por
muestra, el color queda solo para el lado y la muestra chica se marca con `*` ademas del gris.
Skills: no aplica (agregado, endpoint y panel con precedente `lost_alive` / `PerdidasVivo`).
Skills del repo: test-driven-development (rojo visto, arriba), modern-web-guidance (`responsive-table`: sin cambios, `DataTable` ya trae encabezados y caja desplazable), ux-copy (nota y vacio con las palabras de los paneles vecinos), sql-queries (una consulta agrupada, `assertNumQueries(1)`), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 29bcf66a

(revisor 20261223T1814Z-r6it11; dev sin moverse: sin merge) El diff se leyo antes que la ficha, con `revision.md`,
en pasada propia y sin subagentes. Sin disparadores del eje de seguridad (GET de lectura, sin archivos ni red).

- [bug] [LOW] backend/replays/analytics/aggregates.py:696 y frontend/src/mapaYSitio.js:10
  Que pasa: `.values(*_MAPA, ...)` agrupa tambien por `map_name`; si una misma version (`slug`, `map_id`) tiene dos
  nombres guardados, el sitio sale partido en dos filas con la misma etiqueta y la misma `clave` (key repetida en React).
  Como reproducirlo: dos partidas con `map_id=2697268122` y `map_slug="bartlettu"`, una "Bartlett U." (8 rondas) y otra
  "Bartlett University" (9): dos filas "Bartlett U." de 8 y 9, las dos con `*`, en vez de una de 17 sin marca. Alcance
  chico: el slug sale del nombre, asi que hace falta un cambio solo de mayusculas o de punto en `overrides.json`
  editado a mano y sin `retag` (Datos ya reetiqueta al guardar). `by_map` y `by_site` (el CSV) hacen lo mismo.
  Arreglo sugerido: agrupar por `(slug, map_id)` sin el nombre y etiquetar con `_etiquetar_corte`, en las tres a la
  vez para que el panel siga igual al CSV. No frena.

Criterios:
- Tabla, columnas y orden: `test_una_fila_por_mapa_sitio_y_lado`, `test_dos_versiones_del_mismo_mapa_no_se_mezclan`,
  `test_a_igual_rondas_ordena_por_mapa_sitio_y_lado` y el e2e, que compara todas las celdas con la API.
- Numero y filtros: `test_los_dos_lados_suman_la_fila_del_csv` y `test_los_filtros_globales_aplican`; los demas filtros
  entran por `base_queryset`, y las excluidas por `rounds-by-site` en `test_excluir_partida.py`.
- Sin sitio y sin ganador: sus dos tests; la regla es la de `by_site` y quedo en `metricas.md`.
- Muestra y vacio: `test_muestra_chica_en_el_borde`; el texto vacio no es `textoSinFilas` (habla de operadores),
  explicado en Diseno. `metricas.md` y e2e: estan.
- `archivos:` coincide con el diff. Sin tildes en identificadores, con tildes en la UI, sin `print` ni `console.log`.

Seis mutaciones de `by_site_side` (perdidas por `won`, `<=` en el minimo, winrate sobre decididas, sin cada uno de los
dos `exclude`, sin `base_queryset`): las seis caen.

`verificar.sh`: VERDE 85a8debeb (1541 tests backend, 532 vitest, 170 e2e); despues solo cambio esta ficha.

Skill de turno (skillsf99): react-patterns: hooks sin condicion, filas derivadas en el render y sin estado copiado,
respuesta vieja descartada por `useApi`; mirar la estabilidad de las keys dio el LOW de arriba.
Skills: no aplica.
OMC: plan=— · revisión=1 hallazgo (0 arreglados; pasada propia, sin subagente) · verificación=—

Veredicto: aprobar

## QA 2026-12-23 sobre 2da9b223

(qa 20261223T1800Z-r6it09) Bases propias en el scratchpad: vacia, `seed_demo` y una armada con `factories.py` (sitio con 15
y 15 rondas por lado, una sin ganador, tres sin sitio o sin lado, dos versiones de un mapa, un sitio de 87 letras,
partida excluida, partida sin rondas, partida de un jugador y un mapa con todas sus rondas sin sitio). `runserver` en
el 8103.

- [x] **Tabla:** en Chromium, 14 filas en el seed con Mapa, Sitio, Lado, Rondas, Ganadas, Perdidas y Winrate; Enter en
      «Winrate» ordena (0 % arriba) y pone `aria-sort`. El CSV baja las filas en el orden que se ve.
- [x] **Numero y filtros:** recuento propio en SQL y Python contra la API, en las tres bases, sin filtro, Ataque y
      Defensa: 9 de 9 iguales, winrate y marca incluidos. A mano: 5/15 = 33.3 %, 9/15 = 60 %, 1/4 = 25 %. Contra el CSV
      `sites`: B Church del seed 23 + 17 = 40 y 23 ganadas. Con `until=foo`, `days=-1`, `days=99999999999`, `side=xx`,
      `map=noexiste`, `operator=%00`, `session=abc` y vacios: todo 200, sin traceback; vecinos igual. La excluida no sale.
- [x] **Sin sitio y sin ganador:** las de sin sitio y sin lado no salen; la sin ganador cuenta en Rondas (15 = 5
      ganadas + 9 perdidas + 1) y baja el winrate, como dice `metricas.md`.
- [x] **Muestra y vacio:** 15 rondas sin marca, 14 y menos con `*` y en gris (la nota lo explica); con `?map=villa`,
      «Ninguna ronda con sitio conocido con estos filtros.». No es `textoSinFilas`, que habla de operadores (Diseno).
- [x] **`metricas.md` y e2e:** las dos filas estan y coinciden con el codigo; el e2e compara todas las celdas.

**Mutacion** (codigo restaurado despues): lado en `side` y no en `round__my_side`, 9 tests en rojo; ordenar por slug, 1;
winrate sobre decididas, 1. Quitar el `.order_by()` vacio no hace caer nada: es equivalente, Django no mete el orden del
modelo en el `GROUP BY`.

**Accesibilidad:** 0 Critical, 0 Major. Tab recorre el CSV y los siete encabezados con foco de 2 px; a 375 px la tabla
es una region con nombre y foco. Contraste: celdas 14.17:1, winrate en gris, nota y ayuda 5.71:1, chip de Ataque 6.43:1.
Consola limpia a 1280, 640 y 375 px. La pagina desborda igual con el panel y sin el (843 px, idea T13).

**Datos:** denominador = todas las rondas del grupo, `n` a la vista, sin promedio de promedios. Chunk inicial 203.89 kB,
sin cambio. Sin migracion, parser, Electron ni `.ps1`: nada que verificar en el PC.

`verificar.sh`: VERDE 2da9b223a (1541 tests backend, 532 vitest, 170 e2e).

Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (en el telefono el sitio baja una palabra por linea y los numeros quedan fuera de la vista: idea para `ALCANCE.md`, no frena), validate-data (5/15, 9/15, 1/4 y 23 + 17 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: 5 criterios VERIFIED)

## Para el humano

- Donde vive la tabla: el PO eligio Tendencias (ya junta cortes del historial: por dia, por partida, por marcador). Alternativas: Operadores (junto a «Por sitio», que es por operador) o una tabla en el Resumen. Es reversible: si prefieres otra pagina, escribelo en `## Para el equipo` y el Arquitecto la mueve.
