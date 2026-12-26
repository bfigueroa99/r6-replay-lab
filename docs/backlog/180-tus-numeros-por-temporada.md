# 180. Tus numeros por temporada

estado: entregado
candado: -
rama: claude/equipo-dev/180-tus-numeros-por-temporada
tipo: funcionalidad
epica: temporada-y-modo
area: fullstack
prioridad: 2
fuente: ALCANCE.md A3, tramo 1
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_por_temporada.py, frontend/src/temporadas.js, frontend/src/temporadas.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/por-temporada.spec.js, docs/metricas.md
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44, dev 20261224T0235Z-r6it47, revisor 20261224T0259Z-r6it49, qa 20261226T0931Z-cY3Cdu6, release 20261226T0931Z-cY3Cdu6

## PR

`[equipo-dev][fullstack] Tendencias muestra tus números por temporada`. Sin migracion, `recompute` ni dependencias. Como probarlo, en el PR.
La corrida de `check.sh` del commit de entrega, en el PR.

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

(arquitecto 20261224T0212Z-r6it44, sobre dev cf3ce3e8) Filtros duros: pasa (`game_version` ya se guarda; sin migracion, `recompute`, red ni dependencias). El molde es
`by_gamemode`: de ahi sale `_por_dato_de_partida(campo, clave_de, **filters)`, que `by_gamemode` usa sin cambiar lo que devuelve. `temporada_de(version)` lee
`Y<año>S<temporada>` al principio, con corte al final del numero (`Y11S3_Test` y `Y11S3.1` son `(11, 3)`; vacia, minusculas o `Unknown` dan `None`). `by_season` ordena
por la tupla y no por el texto, con Sin temporada al final, en tres consultas; va como clave `by_season` de `/api/trends/`. Todo sale de conteos sumados; el rating usa
el mismo 1.00 en todas las filas; sin flecha ni color de mejora. Frontend: `temporadas.js` (etiqueta y `orden`, porque `DataTable` ordena siempre) y panel «Por
temporada» antes de «Por modo», con el aviso de muestra chica y la nota de una sola fila. Fila en `metricas.md`, seccion «Temporada», distinta de «Temporada en Ubisoft».

Skills del repo: statistical-analysis, testing-strategy.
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

2026-12-24 sobre e615c1ee (revisor 20261224T0259Z-r6it49). Aprobar, sin CRITICAL, HIGH ni MEDIUM. 300 consultas al azar contra una cuenta aparte, 0 diferencias;
`by_gamemode` identico al de dev. Una mutacion que no caia (la vista sin filtros) quedo cubierta en `test_respeta_los_filtros`. Hallazgo LOW, no de esta ficha: la columna
Temporada no se puede reordenar despues de ordenar por otra (pasa igual en Cierre de ronda y Primera baja).
`verificar.sh`: VERDE e615c1ee6 (1755 tests backend, 650 vitest, 220 e2e).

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
