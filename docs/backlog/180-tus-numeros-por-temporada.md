# 180. Tus numeros por temporada

estado: aprobado
candado: -
rama: claude/equipo-dev/180-tus-numeros-por-temporada
tipo: funcionalidad
epica: temporada-y-modo
area: fullstack
prioridad: 2
fuente: ALCANCE.md A3, tramo 1
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_por_temporada.py, frontend/src/temporadas.js, frontend/src/temporadas.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/por-temporada.spec.js, docs/metricas.md
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44, dev 20261224T0235Z-r6it47, revisor 20261224T0259Z-r6it49, qa 20261226T0931Z-cY3Cdu6

## PR

## Que gana quien usa la app

Una tabla en Tendencias con una fila por temporada del juego (Y10S4, Y11S1...): partidas, partidas ganadas, rondas ganadas, K/D y rating. Se ve si mejoraste de una
temporada a otra, que es como se piensa el rango y hoy solo se aproxima eligiendo fechas a mano. El tramo siguiente es el filtro por temporada (idea A15).

## Criterios de aceptacion

- [x] Un endpoint da una fila por temporada, de la mas nueva a la mas vieja, con partidas, ganadas sobre las que tienen resultado, rondas, winrate de ronda, K/D y rating.
      Test con dos temporadas y dos versiones de la misma, que suman en una fila.
- [x] La temporada sale de `Match.game_version` (`Y11S3...` da `Y11S3`). Una version vacia o con otra forma va a «Sin temporada», no se descarta. Test.
- [x] Orden por año y temporada, no alfabetico: `Y9S4` va antes que `Y10S1`. Test.
- [x] Respeta los filtros globales y deja fuera las partidas excluidas (`test_excluir_partida.py`). Test.
- [x] Panel «Por temporada» en Tendencias, con el aviso de muestra chica que usan las otras tablas y su nota de vacio. e2e.
- [x] Fila en `docs/metricas.md`.

## Fuera de alcance

- El filtro global por temporada (A15) y comparar dos temporadas lado a lado.
- Nombres comerciales («Operation ...») y fechas de inicio: serian un catalogo a mano que se pudre.
- Rango o MMR: no estan en el `.rec`.

## Notas del PO

- `by_gamemode` (`aggregates.py`) y su panel «Por modo» son el molde: mismas columnas y misma regla de partidas ganadas.
- La ficha 124 ya muestra en Datos cuantas partidas hay por version; esto agrega como te fue.
- La temporada es la del juego que grabo el replay, no la del rango: una partida jugada el dia del cambio puede quedar en la vieja. Va en la ayuda del panel.
- Sin migracion ni `recompute`: `game_version` ya se guarda al importar.

## Diseno

(arquitecto 20261224T0212Z-r6it44, sobre dev cf3ce3e8) Implementar despues de #167 y #169: comparten `aggregates.py`, `views.py` y `metricas.md`, en otros bloques. Filtros duros: pasa (`game_version` ya se guarda; sin migracion,
`recompute`, red ni dependencias). Una forma obvia, la de `by_gamemode`. El agregado corrio en un spike.

**Agregado** (`aggregates.py`):
- De `by_gamemode` se saca `_por_dato_de_partida(campo, clave_de, **filters) -> dict[clave, fila]`: agrupa tus partidas por `clave_de(valor)` de una columna de `Match` y arma las nueve columnas de hoy
  (`matches`, `matches_decided`, `matches_won`, `match_winrate`, `rounds`, `rounds_won`, `winrate`, `kd`, `rating`). `by_gamemode` lo usa y no cambia lo que devuelve (`test_modo_de_juego.py` pasa sin tocarlo).
- `temporada_de(version) -> tuple[int, int] | None`: `re.compile(r"Y([0-9]{1,3})S([0-9]{1,2})(?![0-9])").match`. Lo que sigue al numero se ignora: `Y11S3`, `Y11S3_Test` y `Y11S3.1` son `(11, 3)`. Vacia, un
  numero suelto, minusculas o `Unknown`: `None`.
- `by_season(**filters) -> list[dict]`: una fila por temporada con `season` (`"Y11S3"`, o `""` sin temporada), de la mas nueva a la mas vieja **por la tupla y no por el texto**, y la fila sin temporada al
  final. Tres consultas, sin importar cuantas partidas.
- `/api/trends/` suma la clave `by_season`, debajo de `by_gamemode`. Sin ruta nueva: `test_excluir_partida.py` ya compara esa.

**Numeros (statistical-analysis).** Todo sale de los conteos sumados de la temporada, nunca de promediar partidas: K/D y rating pesan por ronda. El rating usa el mismo 1.00 (`rating_baseline`, todo tu
historial) en todas las filas, por eso se comparan entre si. Partidas ganadas = ganadas / con resultado, leida de la partida entera: el filtro de lado no la cambia. Rondas ganadas = la regla de *Por modo*.
Con menos de 30 rondas (`MUESTRA_CORTE`) en alguna fila el panel avisa, como los otros cortes. Sin flecha ni color de mejora: entre dos temporadas cambian tambien los mapas, los operadores y los
rivales, y la tabla no puede decir que mejoraste tu.

**Frontend.**
- `temporadas.js`: `filasPorTemporada(bySeason)` agrega `temporada` (la etiqueta, «Sin temporada» si viene vacia) y `orden`, la posicion que trae la API. Hace falta porque `DataTable` siempre ordena, y por
  texto `Y9S4` queda despues de `Y10S1`.
- `Trends.jsx`, panel «Por temporada» justo antes de «Por modo». Se ve siempre, tambien con una sola fila. Tabla con `initialSort` por `orden` ascendente. Columnas: Temporada (`left`, `sortable: false`),
  Partidas, Ganadas (%; el `help` de *Por modo*), Rondas, Rondas ganadas (%), K/D, Rating. `csvName="por-temporada"`, `empty="Sin partidas con estos filtros."`
- `hint`: «Tus números en cada temporada del juego, según la versión que grabó el replay: una partida del día del cambio puede quedar en la anterior.» Con `filasConPocaMuestra`, el «Ojo: alguna fila
  tiene menos de 30 rondas; la diferencia puede ser varianza.» de los paneles vecinos en su lugar.
- Con una sola fila, debajo: «Cuando tengas partidas de otra temporada, acá se comparan.» Si esa fila es «Sin temporada»: «Tus partidas no dicen de qué temporada son.»

**Tests (testing-strategy: la regla en Django, las etiquetas en vitest, la pantalla en e2e).** `test_por_temporada.py`:
- `test_dos_versiones_de_una_temporada_suman_en_una_fila` (los nueve campos a mano, con dos partidas de distinto largo para que promediar por partida de otro numero).
- `test_ordena_por_año_y_temporada` (`Y9S4`, `Y10S1`, `Y11S3`, `Y11S12`); `test_versiones_raras_van_a_sin_temporada` (`""`, `"8111697"`, `"Unknown(9)"`, `"y11s3"`: una fila, la ultima).
- `test_las_filas_suman_las_rondas_del_resumen` (ninguna partida se descarta); `test_una_sin_resultado_cuenta_en_partidas_y_no_en_ganadas`; `test_respeta_los_filtros` (mapa, y lado sin
  cambiar las partidas ganadas); `test_una_excluida_no_entra`; `test_consultas_constantes` (`assertNumQueries(3)` con 2 y con 12 partidas); `test_sin_partidas_da_lista_vacia`.
- vitest: etiqueta y orden, y `undefined` da `[]`.
- e2e, consola limpia. `seed_demo` no trae `game_version`: una fila «Sin temporada», 29 partidas, 203 rondas y su nota. Con `/api/trends/` interceptada como en `modo-de-juego.spec.js` y tres filas (`Y11S1`,
  `Y10S4`, `Y9S4`): salen en ese orden, sin la nota, y con una de 7 rondas aparece el aviso de muestra. El seed no se toca: cambiaria los numeros de otros specs.

**`docs/metricas.md`**: seccion «Temporada» despues de «Modo de juego» con la fila **Por temporada** (de donde sale, que es la version que grabo el replay y no el rango, cada columna con su denominador, «Sin
temporada», y que el rating usa el mismo 1.00 en todas), y «temporada» en la fila *Cortes de Tendencias* de `## Muestra minima`. Ojo: ya existe «Temporada en Ubisoft», que es otra cosa; se aclara.

**Orden:** sacar `_por_dato_de_partida` con los tests de modo en verde -> tests nuevos en rojo -> agregado y vista -> vitest -> panel -> e2e -> `metricas.md`.

**Puede romperse:** los e2e de Tendencias que cuentan paneles o tablas, o buscan «29» o «203» sin acotar.

**Verificacion manual:** en una base real, las partidas de las filas suman las del Resumen, y las temporadas son las de «Partidas por versión del juego» de Datos.

Skills: no aplica (tabla con precedente en el repo). Skills del repo: statistical-analysis (denominadores, base comun del rating y sin veredicto, arriba), testing-strategy (reparto de arriba).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0235Z-r6it47, sobre dev 0d6f42f1, con la 169 adentro) Como el diseno: `_por_dato_de_partida` sale de `by_gamemode` (sus tests pasan sin tocarlos), `temporada_de`, `by_season`, la clave en
`/api/trends/`, `temporadas.js`, el panel antes de «Por modo» y la seccion «Temporada» de `metricas.md`. Sin migracion, `recompute` ni dependencias.

- **En rojo antes:** 23 errores en `test_por_temporada.py` (no existia `by_season`); el vitest, sin modulo. El e2e se escribio junto con el panel y no se vio en rojo.
- **Criterios:** una fila por temporada, `test_dos_versiones_de_una_temporada_suman_en_una_fila` y `test_las_filas_suman_las_rondas_del_resumen`; de donde sale, `TemporadaDeTests` y
  `test_versiones_raras_van_a_sin_temporada`; orden, `test_ordena_por_anio_y_temporada_y_no_por_texto`; filtros y excluidas, `test_respeta_los_filtros`, `test_una_excluida_no_entra` y
  `test_excluir_partida.py`; panel, `por-temporada.spec.js`.
- **Mutaciones:** ordenar por texto, sacar el corte del final de la expresion y buscarla en cualquier parte de la version tiran cada una su prueba.
- **A mano:** `seed_demo` con siete versiones repartidas. `Y11S3` da 63 rondas, 36 ganadas (57,1 %) y K/D 0,56, igual que sumando las filas de la base. Con `?map=bank` la tabla se filtra. Consola limpia.
- **Desvios:** la nota de una sola fila no sale con filtros puestos: con un filtro de fechas las otras temporadas existen y no se ven, y «cuando tengas partidas de otra temporada» seria falso
  (`notaDeTemporadas`). La otra dice «Estas partidas» y no «Tus partidas», que vale tambien filtrando. `ano` en el nombre de la prueba quedo `anio`.
- **Visto de paso:** a 320 y 375 px Tendencias se desplaza de costado (843 px), con el panel y sin el: es la idea T13, de antes.

`verificar.sh`: VERDE 6b8d2212a (1742 tests backend, 650 vitest, 220 e2e); despues solo cambio esta ficha.

Skills: no aplica (tabla con precedente en el repo). De turno, react-patterns (skillsf99): filas y nota derivadas en el render, claves por temporada.
Skills del repo: test-driven-development (rojo arriba), ux-copy (la nota que mentia con filtros), verification-before-completion. modern-web-guidance leida, sin buscar guias: la tabla es la de los paneles vecinos.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-24 sobre e615c1ee (revisor 20261224T0259Z-r6it49), con dev 6b6c9451 (la 175) adentro. Aprobar, sin CRITICAL, HIGH ni MEDIUM. La ficha se leyo antes que el diff: no fue a ciegas.

- 60 bases al azar (0 a 12 partidas, 14 formas de version, excluidas, sin resultado) por cinco juegos de filtros, contra una cuenta aparte hecha fila por fila: 300 consultas, 634 filas,
  **0 diferencias** en temporada, orden, partidas, con resultado, ganadas, rondas, K/D y winrate.
- `by_gamemode` se reescribio por dentro: en las mismas 300 consultas da identico al de `dev`.
- Mutaciones propias: «Sin temporada» primero y las partidas sin resultado en el denominador tiran cada una su prueba. Que la vista llamara a `by_season` **sin los filtros** no tiraba
  ninguna: se agrego a `test_respeta_los_filtros`, que ahora cae.
- Los seis criterios, cubiertos. El diff no sale de `archivos:`; fila en `metricas.md`, que dice lo mismo que el codigo.
- El rating no entro en la cuenta aparte: lo cubre la prueba que lo compara con el del Resumen.

Hallazgo, no frena:
- [estilo] [LOW] `Trends.jsx`, columna Temporada (`sortable: false`): despues de ordenar por K/D no hay forma de volver al orden por temporada sin recargar. Pasa igual en las otras tablas con
  `orden` (Cierre de ronda, Primera baja), asi que no es de esta ficha.

`verificar.sh`: VERDE e615c1ee6 (1755 tests backend, 650 vitest, 220 e2e). Despues solo cambio esta ficha.

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo LOW (0 arreglados; pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA 2026-12-26 sobre ed971c54 (qa 20261226T0931Z-cY3Cdu6)

Con dev e233e4e6 (la #195) fusionado en la rama. Ejercitada la app, no el diff. Todos los criterios pasan: `aprobado`.

- `check.sh` (con `verificar.sh`): VERDE ed971c545, 1770 tests backend, 656 vitest, 222 e2e.
- Base sembrada (scratchpad, `factories.build_dataset` con 12 partidas de 7 rondas; versiones `Y11S3`, `Y11S3_Test`, `Y11S3.1`, `Y9S4` x2, `Y10S1` x2, `Y11S12`, `""`,
  `y11s3`, `8111697` y `Unknown(9)` en una partida excluida; una `Y10S1` con `won=None`), `runserver` y `curl /api/trends/`: cinco filas en orden `Y11S12`, `Y11S3`, `Y10S1`,
  `Y9S4`, Sin temporada; las partidas suman 11 (la excluida no entra); `Y10S1` da 2 partidas y 1 con resultado; `""`, `y11s3` y `8111697` van juntas a Sin temporada.
- Bordes: `?until=foo`, `?page=-1` y `?map=` dan lo mismo que sin filtros; `?map=bank` deja 2 filas; `?side=Attack` cambia rondas, K/D y rating pero no Ganadas;
  `?since=2030-01-01` da `[]`. Base vacia: 200 y `by_season: []`.
- Recalculado a mano desde la base (SQL sobre `RoundPlayer` tuyas, sin excluidas): `Y11S3` 11 bajas / 21 muertes = 0,52 y `Y9S4` 8 / 14 = 0,57, iguales a la API;
  rondas ganadas `Y11S3` 12 / 21 = 57,1 %.
- validate-data sobre la fila de `metricas.md`: dice el denominador de cada columna; sin resultado en toda la fila, `_pct(0, 0)` da `None`, no divide por cero; K/D y rating
  sobre conteos sumados, sin promedio de promedios; la tabla muestra las rondas, que son el `n`.
- Chunk inicial de `vite build`: 206 825 B en dev y en la rama (0 %); el de Tendencias, 45 112 -> 46 288 B (+2,6 %).
- accessibility-review en Chromium (Playwright, base sembrada): el panel tiene su encabezado «Por temporada» y una tabla con siete columnas; el orden de K/D se alcanza con
  el teclado (`button.th-orden` con foco) y Enter deja `aria-sort="descending"`; contraste medido de la celda 14,2:1 y del aviso 16,0:1; consola sin errores. Sin
  Critical ni Major.
- Mutaciones propias: invertir año y temporada en la etiqueta (5 de 11 caen en `test_por_temporada`), mostrar la nota de una fila tambien con filtros y dejar la
  etiqueta vacia sin «Sin temporada» (cae 1 vitest cada una).
- Sin migracion, `recompute`, parser, Electron ni `.ps1`: no hay Verificar en el PC.

Skills del repo: accessibility-review (0 Critical, 0 Major), validate-data (2 valores recalculados, iguales), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con los criterios y la salida de cada comando, sin subagente)

## Para el humano

(nada)
