# 149. CSV de tus rondas, un jugador por fila

estado: aprobado
candado: -
rama: claude/equipo-dev/149-csv-por-ronda-y-jugador
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: ALCANCE.md H2
archivos: backend/replays/analytics/aggregates.py, backend/replays/export.py, backend/replays/views.py, backend/tests/test_export.py, frontend/src/exportarRondas.js, frontend/src/exportarRondas.test.js, frontend/src/App.jsx, frontend/src/pages/Datos.jsx, frontend/e2e/humo.spec.js, docs/metricas.md, README.md
turnos: po 20261207T1839Z-sf5dbine, arquitecto 20261223T1906Z-r6it12, dev 20261223T2005Z-r6it16, revisor 20261223T2112Z-r6it19, qa 20261223T2137Z-r6it23

## PR

## Que gana quien usa la app

Hoy el CSV solo baja agregados ya cocinados (por mapa, por operador, por
partida); para mirar algo que la app no calcula hay que abrir la base con una
consola. Con esto se baja, con los filtros de siempre, una fila por jugador y
por ronda de tus rondas (los diez de cada ronda, tu fila marcada) para
analizarlo en una planilla o con pandas.

## Criterios de aceptacion

- [x] `/api/export/?table=round_players` lista la tabla nueva en `tables` y
      baja un CSV con una fila por `RoundPlayer` de las rondas en que jugaste
      que pasan los filtros globales (los mismos de `base_queryset`): tu fila
      y las de los otros nueve jugadores de esa ronda. Test Django con una
      partida de dos rondas de 3 jugadores -> 6 filas.
- [x] Columnas fijas e identificatorias primero: partida (`match_id`,
      `played_at`, mapa con version, `match_type`), `round_number` (base 1,
      como la UI), `side`, `username`, `player_id`, `is_me`, equipo propio o
      rival, `won`, `operator`, `spawn`, `kills`, `died`, `headshots`,
      `opening_kill`, `opening_death`, `trade_kills`, `was_traded`,
      `survived`, `kst`, `one_vx`, `clutch_vs`, `death_elapsed`. Sin
      `assists` ni `score` (el `.rec` ya no los atribuye,
      `docs/formato-rec.md`). Test que fija la cabecera.
- [x] Una partida excluida no aparece (regla de `CLAUDE.md`: la tabla sale de
      `rondas_contables()`), y la ruta queda cubierta por
      `test_excluir_partida.py` como el resto de los CSV.
- [x] Consultas constantes: `assertNumQueries` igual con 1 y con 10 rondas.
- [x] En Datos, un enlace "Descargar tus rondas (CSV)" que apunta a
      `/api/export/?table=round_players` con los filtros globales puestos, y
      su ayuda dice que trae una fila por jugador y ronda; e2e que lo
      encuentra, su `href` y que la respuesta es `text/csv` con la cabecera
      esperada sobre `seed_demo`.
- [x] Fila en `docs/metricas.md` (o en la seccion de exportacion, si existe)
      que dice que trae cada columna y que no trae.

## Fuera de alcance

- El feed de bajas evento por evento (idea H15).
- Exportar una sola partida desde su detalle (idea H16, tramo siguiente).
- Cambiar el boton de CSV de las tablas de la UI (punto y coma, Excel):
  este es el camino de scripting de `export.py`, CSV estandar.
- Columnas que el `.rec` no trae (dano, armas, coordenadas, asistencias).

## Diseno

(arquitecto 20261223T1906Z-r6it12, sobre dev d4cb563f) Filtros duros: pasa (columnas ya guardadas; GET, sin red, POST,
dependencias, migracion ni `recompute`). Una forma obvia: sin arena ni consenso.

**Premisas revisadas.**
1. *`to_csv` no sirve tal cual.* `_columnas` reordena con `_PRIMERAS` y sin filas no escribe cabecera. Esta tabla necesita
   cabecera fija, tambien vacia (un script la lee igual): `to_csv` acepta el orden como argumento opcional y las demas
   tablas no cambian ni un byte.
2. *Datos no tiene barra de filtros* ni los lee de la URL. Un enlace que filtra sin decirlo engaña: la pagina dice que
   filtros van puestos y ofrece tambien la descarga entera.
3. *Este archivo si lo abre una persona.* Los nicks son de replays ajenos y en una planilla uno que empieza con `=`, `+`,
   `-` o `@` se ejecuta. El boton de las tablas ya lo evita (`textoParaPlanilla`, README «Sacar los datos»); aca se hace lo
   mismo en `username`. `player_id` queda para cruzar.
4. *Propio o rival* sale de comparar `team_index` con **tu** fila de esa ronda, como el resto de la app, y no con
   `Match.my_team_index`.

**Regla.** Una fila por `RoundPlayer` de cada ronda que pasa `base_queryset(**filters)`: los filtros eligen **rondas** por tu
fila (con `side=Attack` salen los diez de tus rondas de ataque, los rivales con `side` Defense).

**Consulta (spike sobre `seed_demo`: 203 rondas, 1320 filas, 1 consulta, 21 ms).**
`RoundPlayer.objects.filter(round_id__in=base_queryset(**filters).values("round_id"))`, con `mi_equipo` =
`Subquery(_mia_en_la_ronda().filter(round_id=OuterRef("round_id")).values("team_index")[:1])`, `.values_list(...)`, en
orden `-round__match__played_at, -round__match_id, round__number, -is_me, team_index, player_id`. El IN es una subconsulta
y no una lista de ids (SQLite tiene tope de parametros). La etiqueta del mapa, de `etiquetas_de_mapas` (la segunda
consulta). Control del spike: `side=Attack` da 756 filas.

**Columnas, en este orden** (`COLUMNAS_POR_JUGADOR`): `match_id`, `played_at`, `map`, `match_type`, `round_number`
(`number + 1`), `side`, `username`, `player_id`, `is_me`, `team` (`propio` / `rival`), `won`, `operator`, `spawn`, `kills`,
`died`, `headshots`, `opening_kill`, `opening_death`, `trade_kills`, `was_traded`, `survived`, `kst`, `one_vx`,
`clutch_vs`, `death_elapsed`. `match_id` es el id de la app (el de `/partidas/<id>`). Booleanos `si` / `no` y nulo vacio,
como `_valor` ya hace en las otras tablas.

**Archivos:**
- `aggregates.py`, debajo de `trend_by_match`: `COLUMNAS_POR_JUGADOR` y `round_players(**filters) -> list[dict]`.
- `export.py`: `"round_players": ("rondas-por-jugador", _round_players)`, que escapa `username` con `_sin_formula(texto)`
  (apostrofo delante si empieza con `=`, `+`, `-`, `@`, tab o retorno); `COLUMNAS = {"round_players":
  agg.COLUMNAS_POR_JUGADOR}`; `to_csv(rows, delimiter=",", columnas=None)`. Actualizar el docstring del modulo: esta tabla
  tambien se baja desde Datos.
- `views.py`, `export_table`: pasa `exportador.COLUMNAS.get(table)`.
- `backend/tests/test_export.py`, clase `RondasPorJugadorTests`: `test_una_fila_por_jugador_y_ronda` (2 rondas de 3 -> 6);
  `test_cabecera_fija` (la lista literal, sin `assists` ni `score`); `test_sin_filas_queda_la_cabecera`;
  `test_el_lado_filtra_tus_rondas_y_trae_a_los_dos_equipos`; `test_propio_y_rival_segun_tu_fila` (tu `team_index` 1);
  `test_ronda_en_que_no_jugaste_no_sale`; `test_numero_de_ronda_como_en_la_pantalla`;
  `test_un_nick_que_parece_formula_va_con_apostrofo` (y `player_id` intacto); `test_dos_versiones_del_mapa`;
  `test_consultas_constantes` (2 con 1 y con 10 rondas); `test_las_otras_tablas_no_cambian_de_cabecera` (`maps` contra
  `_columnas`). `test_excluir_partida.py` ya recorre `export.TABLES`: cubre la excluida sin tocarlo.
- `frontend/src/exportarRondas.js` + `.test.js`: `enlaceRondas(filtros)` -> `/api/export/` + `qs({table: 'round_players',
  ...filtros})` y `textoFiltros(filtros)` -> `''` o «Lleva los 2 filtros que tienes puestos en las otras páginas.» (con
  singular). Contar con `filtrosDeUrl(queryDeFiltros(filtros))`, para no sumar vacios. Vitest de los dos.
- `frontend/src/App.jsx`: `<Datos filters={filters} />`. `frontend/src/pages/Datos.jsx`: panel nuevo «Tus rondas en CSV»
  antes de «Fuera de tus números», con `hint` «Una fila por jugador y ronda: los diez de cada ronda que jugaste, con tu
  fila marcada. Es CSV con comas, para pandas o un script; en Excel en español, ábrelo con Datos > Desde texto/CSV.»,
  `<a className="btn small" href download>` «Descargar tus rondas (CSV)», el texto de los filtros y, solo si hay, un segundo
  enlace «Descargar todas, sin filtros».
- `frontend/e2e/humo.spec.js`: `Datos baja tus rondas por jugador`: el `href` sin filtros; la respuesta es `text/csv`, con la
  cabecera esperada y 1320 filas (contra la API: una mas que las lineas de datos); con un filtro puesto en Partidas y
  llegando por el menu, los dos enlaces y el `map=` en el primero; consola limpia.
- `docs/metricas.md`, en `## Datos`: fila **Tus rondas en CSV** (la regla, que trae cada columna o a que fila remite, y que no
  trae: asistencias, score, armas, daño, posiciones). `README.md`, «Sacar los datos»: una linea con la tabla nueva.

**Orden:** tests de Django en rojo -> `round_players` -> `export.py` y vista -> vitest -> helper -> panel -> e2e -> docs.

**Puede romperse:** nada comparte filas con esto; 144 y 146 tocan `aggregates.py`, `views.py`, `humo.spec.js` y `metricas.md`
y la 159 ademas `App.jsx`: conflicto de contexto, no de logica. Una base de 6000 rondas da unas 60 000 filas en memoria:
medirlo con una base inflada en el scratchpad y anotar el tiempo; si pasa de 5 s, `iterator()` y respuesta por partes.

**Verificacion manual:** abrir el archivo con `csv.DictReader` y sumar `kills` de `is_me=si`: igual que Bajas del Resumen.
**Verificar en el PC:** en la app de escritorio, el enlace abre el dialogo de guardar (es una descarga de la misma URL de la
app; `main.cjs` solo frena navegaciones a otros sitios).

Skills: no aplica (tabla nueva en un exportador que ya existe).
Skills del repo: testing-strategy (regla, cabecera y consultas en `TestCase`; enlace y texto en vitest; la descarga real en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2005Z-r6it16, sobre dev d2b5174e) El diseno completo: `COLUMNAS_POR_JUGADOR` y `round_players` debajo de
`trend_by_match`, la tabla `round_players` en `export.py`, el panel «Tus rondas en CSV» en Datos, el e2e, la fila de `metricas.md`
y el parrafo del README. Sin migracion, `recompute` ni dependencias.

**Criterio -> test** (`RondasPorJugadorTests` de `test_export.py`, salvo aviso):
- Una fila por jugador, con los filtros: `test_una_fila_por_jugador_y_ronda`,
  `test_el_lado_filtra_tus_rondas_y_trae_a_los_dos_equipos`, `test_ronda_en_que_no_jugaste_no_sale`,
  `test_la_partida_mas_nueva_primero_y_sus_rondas_en_orden`.
- Columnas: `test_cabecera_fija`, `test_sin_filas_queda_la_cabecera`, `test_los_valores_de_una_fila` (las 25),
  `test_propio_y_rival_segun_tu_fila`, `test_quien_sobrevive_no_tiene_segundo_de_muerte`, `test_dos_versiones_del_mapa`,
  `test_un_nick_que_parece_formula_va_con_apostrofo`, `test_las_otras_tablas_no_cambian_de_cabecera`.
- Excluidas: `test_excluir_partida.py` recorre `export.TABLES` y la toma sola. Consultas: `test_consultas_constantes` (2).
- Datos: e2e «Datos baja tus rondas por jugador» (href, `text/csv`, cabecera, 1320 filas, el clic baja el archivo sin salir de la
  pagina, y con `map=bank` los dos enlaces) y 5 de vitest.

**Desvios:**
- **`won` va vacio en una ronda sin ganador conocido.** El diseno no lo decia: `RoundPlayer.won` no admite nulo y el import guarda
  False para los diez, asi que en el archivo la ronda figuraria perdida por los dos equipos y bajaria un winrate calculado
  afuera. Lo fija `test_una_ronda_sin_ganador_no_figura_perdida`; la app hace lo mismo con `my_team_won` nulo.
- `mi_equipo` usa `_MI_EQUIPO`, la subconsulta que ya tienen los duelos, en vez de escribir otra igual.
- Los botones usan la clase `ajustes-botones` (flex con salto de linea): no hace falta CSS nuevo.

**Comprobado aparte (validate-data):** sobre `seed_demo`, sumar las filas `is_me=si` da lo mismo que el Resumen en rondas, bajas,
muertes, headshots, rondas ganadas, aperturas ganadas y perdidas, KST, sobrevividas, trades y muertes tradeadas (203, 99, 173, 30,
116, 15, 27, 85, 30, 1, 13), y las que se compararon coinciden tambien con lado, mapa y lado, operador, tipo y sesion. Con
`side=Attack`, 756 filas, las del spike. Ninguna ronda tiene mas de 5 por equipo ni dos resultados en el mismo equipo.
**Carga:** 65 320 filas (6,0 MB) en 1,2 a 1,4 s, bajo los 5 s del diseno: sin respuesta por partes.
**Mutaciones:** ocho, siete en rojo; sobrevivia quitar `-is_me` del orden, y ahora lo mira `test_propio_y_rival_segun_tu_fila`.
**Capturas** a 1280 y 375 px: la pagina no desborda y los botones bajan de linea.

**TDD:** en rojo antes del codigo: 12 de los 14 tests nuevos de Django (sin la tabla, 400; uno fija que las demas no cambian, y el de
sin ganador fallo primero por la fabrica: su rojo es el de la mutacion) y
vitest sin `exportarRondas.js`. El e2e se escribio con el panel hecho: no se vio en rojo.

`verificar.sh`: VERDE 2e90200e0 (1594 tests backend, 558 vitest, 182 e2e). Despues solo cambio esta ficha.

**Verificar en el PC:** en la app de escritorio, «Descargar tus rondas (CSV)» abre el dialogo de guardar.

Skills: no aplica (tabla nueva en un exportador que ya existe). Skill de turno (skillsf99): validate-data (cruce de totales, nulos y denominador de `won`).
Skills del repo: test-driven-development (rojo visto, arriba), ux-copy (boton con verbo y objeto; el texto dice que filtros lleva), modern-web-guidance (mirada; ninguna guia sobre enlaces de descarga), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-23 sobre b9fe1e4f (revisor 20261223T2112Z-r6it19, como QA con la 159 tomada; dev c0a4d7e9 fusionado sin conflictos).
Un hallazgo, LOW; no frena:

- [bug] [LOW] frontend/src/pages/Datos.jsx, `hint` del panel
  Que pasa: manda a abrir el archivo en Excel en español con Datos > Desde texto/CSV, y `death_elapsed` va con punto
  decimal (`41.5`). Ese asistente convierte los numeros con la configuracion regional: donde el decimal es la coma puede
  leer 415 o dejarlo como texto, sin avisar.
  Por que es cierto: el punto decimal esta a la vista en el archivo; lo que hace Excel **no se pudo probar aca** y va a
  Verificar en el PC. Es la unica columna con decimales.
  Arreglo sugerido, si se confirma: que el texto diga que el decimal es el punto (configuracion regional «Inglés» al importar).

Lo demas, sin hallazgos:
- **Numeros,** con un script aparte sobre `seed_demo`: 1320 filas de 203 rondas; `won` coincide con el ganador de la ronda visto
  desde el equipo de cada fila en las 1320, `survived` es lo contrario de `died`, y `death_elapsed` esta solo en quien murio.
  Tras `recompute`, `kills` es igual a las bajas a rivales del feed en las 1320, y `clutch_vs` llega tambien a los otros
  nueve. Las aperturas y muertes del seed no se pueden contrastar con su feed: las inventa aparte.
- **Bordes:** quince consultas (`until=foo`, `since=2026-13-45`, `days=-1`, `session=99`, `session=abc`, `map=zz`, `side=x`,
  `operator='`, `sep=;`...) dan 200; sin rondas queda la cabecera.
- **Mutaciones propias,** cinco, todas en rojo: la consulta sin `base_queryset`, `round_number` desde 0, `won` sin el caso nulo,
  `team` contra el equipo 0 y la tabla sin columnas fijas.
- **Pantalla,** en Chromium a 1280 y 375 px, llegando por el menu con `?map=bank&days=90`: dice «2 filtros», los dos `href` son los
  esperados, Enter sobre el enlace baja el archivo sin salir de Datos, los botones miden 28 px de alto, sin desborde y con la
  consola limpia.
- **Criterios:** los seis tienen su test. El desvio de `won` vacio esta explicado y es lo que hace el resto de la app.

`verificar.sh`: VERDE b9fe1e4f8 (1610 tests backend, 568 vitest, 183 e2e).

Veredicto: aprobar.

Skills del repo: verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=1 hallazgo (0 arreglados; pasadas propias en los dos ejes con `revision.md`, sin subagente; la ficha se
leyó antes que el diff) · verificación=—

**Verificar en el PC:** en Excel en español, Datos > Desde texto/CSV con este archivo: `death_elapsed` tiene que quedar por
debajo de 200 (41,5 y no 415).

## QA

### QA 2026-12-23 sobre feb90eb79 (qa 20261223T2137Z-r6it23; codigo igual a b9fe1e4f, dev c0a4d7e9 dentro)

`verificar.sh`: VERDE feb90eb79 (1610 tests backend, 568 vitest, 183 e2e).

Servidor real (`runserver`) con tres bases en el scratchpad: vacia, `seed_demo` y una armada con `factories.py`.

- **Criterio 1, una fila por jugador:** `curl "$B/api/export/?table=round_players"`: 1320 filas de tus 203 rondas, lo mismo que un
  `select count(*)` directo; ninguna clave (`match_id`, `round_number`, `player_id`) repetida.
- **Criterio 2, cabecera:** las 25 columnas en orden, tambien con la base vacia (217 bytes, solo la cabecera) y con `sep=;`.
- **Criterio 3, excluida:** la partida excluida, la que tiene rondas sin jugadores y la que no jugaste no salen.
- **Criterio 4, consultas:** `test_consultas_constantes` (2 con 1 y con 10 rondas).
- **Criterio 5, Datos:** en Chromium a 1280 y 375 px, llegando por el menu con mapa y lado puestos: «Lleva los 2 filtros», los dos
  enlaces con su `href`, Enter baja `r6-rondas-por-jugador-20261223.csv` sin salir de la pagina, sin desborde, consola limpia.
- **Criterio 6, `metricas.md`:** cada columna del archivo esta en la fila «Tus rondas en CSV».

**Recalculado:** sumar `is_me=si` da lo del Resumen en rondas, bajas, muertes, headshots, aperturas ganadas y perdidas, KST y
winrate, con seis combinaciones: sin filtros (203, 99, 173, 30, 15, 27, 41,9 %, 57,1 %), `side=Attack` (116, 60, 98...), `map=bank`
(70, 36, 58...), `operator=Ash` (39, 20, 39...), `session=0` (7, 5, 5...) y `map=bank&side=Defense` (30, 14, 26...). Las bajas y
muertes de los diez suman 606 y 817, igual que en SQL.
**Bordes, todos 200 y sin traza en el servidor:** `until=foo`, `since=2026-13-45`, `page=-1`, `map=`, `side=`, `session=99`,
`session=abc`, `days=-1`, `operator=%00`, `operator='`. Un POST da 403; una tabla que no existe, 400. Un nick con coma, comillas y
salto de linea vuelve entero al leerlo con `csv`; `=HYPERLINK(...)` sale con apostrofo; ronda sin ganador, `won` vacio;
operador y spawn vacios, celdas vacias.
**Mutaciones,** tres, todas en rojo: ronda desde 0 (5 tests), quitar `@` de los nicks (1) y la consulta sin `base_queryset` (4,
entre ellos la guardia de `test_excluir_partida.py`).
**Tamaño:** el chunk inicial pasa de 204 605 a 204 632 bytes.

Sin hallazgos nuevos. El LOW de la revision (decimales en Excel) sigue sin poder probarse aca: queda en Verificar en el PC.

**Deuda mirada en el diff** (de turno: tech-debt; impacto + riesgo por 6 menos esfuerzo): la lista de prefijos de formula vive dos
veces, en `_sin_formula` y en `textoParaPlanilla` (1+2 por 5 = 15): son dos lenguajes, el comentario de una nombra a la otra y cada
una tiene su test. No pide ficha.

Skills: tech-debt (de turno, skillsf99).
Skills del repo: accessibility-review (0 hallazgos: contraste 5,71:1 en la nota y 12,92:1 en los botones, 28 px de alto, foco visible y
en orden), design-critique (0: sigue a los otros paneles de Datos), validate-data (los valores de arriba; sin promedio de
promedios ni tasas), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: los seis criterios con su salida)

## Para el humano

(nada)
