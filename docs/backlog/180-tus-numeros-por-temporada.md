# 180. Tus numeros por temporada

estado: en curso 2026-12-24
candado: dev 2026-12-24 03:28 UTC
rama: claude/equipo-dev/180-tus-numeros-por-temporada
tipo: funcionalidad
epica: temporada-y-modo
area: fullstack
prioridad: 2
fuente: ALCANCE.md A3, tramo 1
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_por_temporada.py, frontend/src/temporadas.js, frontend/src/temporadas.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/por-temporada.spec.js, docs/metricas.md
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44, dev 20261224T0235Z-r6it47

## PR

## Que gana quien usa la app

Una tabla en Tendencias con una fila por temporada del juego (Y10S4, Y11S1...): partidas, partidas ganadas, rondas ganadas, K/D y rating. Se ve si mejoraste de una
temporada a otra, que es como se piensa el rango y hoy solo se aproxima eligiendo fechas a mano. El tramo siguiente es el filtro por temporada (idea A15).

## Criterios de aceptacion

- [ ] Un endpoint da una fila por temporada, de la mas nueva a la mas vieja, con partidas, ganadas sobre las que tienen resultado, rondas, winrate de ronda, K/D y rating.
      Test con dos temporadas y dos versiones de la misma, que suman en una fila.
- [ ] La temporada sale de `Match.game_version` (`Y11S3...` da `Y11S3`). Una version vacia o con otra forma va a «Sin temporada», no se descarta. Test.
- [ ] Orden por año y temporada, no alfabetico: `Y9S4` va antes que `Y10S1`. Test.
- [ ] Respeta los filtros globales y deja fuera las partidas excluidas (`test_excluir_partida.py`). Test.
- [ ] Panel «Por temporada» en Tendencias, con el aviso de muestra chica que usan las otras tablas y su nota de vacio. e2e.
- [ ] Fila en `docs/metricas.md`.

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

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

(nada)
