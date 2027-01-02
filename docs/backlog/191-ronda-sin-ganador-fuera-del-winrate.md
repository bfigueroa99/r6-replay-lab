# 191. Una ronda sin ganador legible no entra al winrate

estado: entregado
candado: -
rama: claude/equipo-dev/191-ronda-sin-ganador-fuera-del-winrate
tipo: bug
epica: datos-nuevos-del-parser
area: fullstack
prioridad: 1
fuente: ALCANCE.md P14, tramo 2 de la ficha 176 (partida: esta es el denominador, la 192 el ganador nulo); Benjamin eligio «Sacarla del winrate» el 2027-01-02 03:44 UTC (`## Para el equipo` de ESTADO.md)
archivos: backend/replays/analytics/aggregates.py, backend/replays/analytics/coach.py, backend/replays/export.py, backend/tests/test_ronda_sin_ganador.py (nuevo), backend/tests/test_aggregates.py, backend/tests/test_export.py, backend/tests/test_mapa_y_sitio.py, backend/tests/test_coach.py, backend/tests/test_sitios_de_partida.py, frontend/src/rondasGanadas.js (nuevo), frontend/src/rondasGanadas.test.js (nuevo), frontend/src/records.js, frontend/src/records.test.js, frontend/src/compararPartidas.js, frontend/src/compararPartidas.test.js, frontend/src/companerosPorLado.js, frontend/src/companerosPorLado.test.js, frontend/src/sitiosDePartida.js (de la 173), frontend/src/sitiosDePartida.test.js (de la 173), frontend/src/components/SitiosDePartida.jsx, frontend/src/duracion.js, frontend/src/duracion.test.js, frontend/e2e/sitios-de-partida.spec.js, frontend/src/components/MapaYSitio.jsx, frontend/src/pages/Duelos.jsx, frontend/src/pages/Trends.jsx, frontend/src/pages/Dashboard.jsx, frontend/src/pages/MatchDetail.jsx, frontend/e2e/partida-sin-rondas.json, docs/metricas.md
turnos: po 20270102T0345Z-r6it52, arquitecto 20270102T0351Z-r6it53, dev 20270102T0450Z-r6it61, revisor 20270102T0509Z-r6it62, dev 20270102T0450Z-r6it61, revisor 20270102T0534Z-r6it62, qa 20270102T0553Z-r6it63, release 20270102T0553Z-r6it63

## PR

`[equipo-dev][fullstack] Una ronda sin ganador ya no baja tu porcentaje de rondas ganadas`. La regla la decidió Benjamin el 2027-01-02. Sin migracion, `recompute` ni dependencias: se calcula al consultar.
La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

«Rondas ganadas» pasa a ser ganadas / rondas **con ganador** en todas las pantallas (hoy la mayoría divide por todas y unas pocas ya no), y se ve cuántas quedaron sin ganador. Es el paso previo a la 192,
que deja de inventar el ganador que el replay no dice: sin este, esas rondas contarían como perdidas.

## Criterios de aceptacion

Partida por el arquitecto el 2027-01-02: aca va el denominador; el ganador nulo, `recompute`, el 1vX y sus documentos son la ficha 192. Sola no mueve ningun numero de una base importada (hoy toda ronda
tiene ganador, aunque sea supuesto): deja todo listo para que la 192 no cuente esas rondas como perdidas.

- [x] **El denominador es uno.** En cada lugar de «Donde se cuenta mal hoy», winrate = ganadas / rondas con ganador, y vacío (no 0 %) si no hay ninguna. Un test recorre todas las rutas y
      todos los CSV con rondas sin ganador en la base y comprueba cada winrate de ronda contra una cuenta aparte, como hace `test_excluir_partida.py` con las excluidas: una ruta nueva
      que divida por todas lo tiene que romper.
- [x] **Lo demás no se mueve.** Rondas, K/D, KPR, KST, rating, supervivencia, aperturas ganadas y presencia siguen sobre todas las rondas. Sin rondas
      sin ganador, ningún número cambia: `seed_demo` y sus e2e quedan iguales. Test.
- [x] **Se ve sobre cuántas.** «N de M» (Inicio, detalle, Mejor día y Comparar partidas) usa las rondas con ganador como M, y el Inicio y el detalle suman «· K sin ganador» si hay alguna.
      Los CSV ganan `rounds_decided` y conservan los nombres y el orden de las columnas que ya tienen. Una partida sin ninguna ronda con ganador deja un hueco en los gráficos, no un
      punto en 0 %. Compañeros «Por lado» no revienta con rondas y winrate vacío. vitest y e2e.
- [x] `docs/metricas.md` dice la regla nueva en las filas de la lista de abajo, menos la de 1vX (ficha 192).

## Donde se contaba mal

Diez cuentas de `aggregates.py` (`derive`, `desglose_aperturas`, Mejor dia, `by_site_side`, la base de «vs. tu lado», las dos sinergias, `first_teammate_death`, `teamkills` y `rounds_vs_operator`), la banda de ruido, seis senales
del Coach, 11 CSV y los «N de M» de la interfaz. Con 39 de 203 rondas sin ganador, Inicio decia 42,9 % donde corresponde 53,0 %. La tabla completa, en `git log`.

## Datos ya importados

Los winrates se calculan al consultar: el denominador nuevo rige solo, sin migración ni `recompute`. Corregir **quién ganó** en lo ya importado es la ficha 192.

## Fuera de alcance

- Dejar una ronda sin ganador, `recompute`, el 1vX sin ganador y el texto del aviso: ficha 192.
- El resultado de la **partida** y su marcador.
- Desempatar por una desactivación leída (idea P15) y releer una partida desde la app (G11).
- Cambiar los mínimos de muestra: las filas y los avisos siguen contando rondas, salvo Mejor día y la banda de ruido, donde el `n` es del winrate.

## Diseno

(arquitecto 20270102T0351Z-r6it53) El detalle, en `git log`. Una sola definicion del denominador, `_CON_GANADOR`, que mira `Round.my_team_won` y no `won`; `derive` nunca cae a `rounds` en silencio. Los minimos de muestra siguen en
rondas jugadas, salvo Mejor dia y la banda de ruido. `rounds_decided` va al final de los CSV para no correr las columnas de nadie.

Skills del repo: statistical-analysis, testing-strategy. De turno: validate-data.
OMC: plan=APPROVE (pasada propia, sin subagentes, 2 vueltas) · revisión=— · verificación=—

## Implementacion

(dev 20270102T0450Z-r6it61) Como el diseno. El guardia daba 451 winrates distintos con el codigo viejo y 0 con el arreglo; 17 denominadores vueltos de a uno a la regla vieja caen los 17. `seed_demo` contra dev: ningun numero cambia.

- `synergy_by_side` no expone `rounds_decided`: la pantalla no lo usa.
- Coach, dos textos que cambian tambien con datos de hoy, en casos raros: el peor mapa con un lado **nunca jugado** dice «—» y no «0%», y Duelos de apertura calla los dos winrates si no ganaste (o no perdiste) ninguna.

Skills del repo: test-driven-development, ux-copy, verification-before-completion. De turno: testing-with-discernment.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## Revision

(revisor 20270102T0509Z-r6it62 y 20270102T0534Z-r6it62) Segunda pasada sobre e99b7c66: **aprobar**. El detalle, en `git log`.

- [MEDIUM, arreglado] «De siempre» y la fatiga del Coach ponian al lado del porcentaje las rondas jugadas y no las del porcentaje. Tres LOW del mismo tipo, tambien arreglados.
- [LOW, queda] coach.py (`_rondas_del_winrate`): con una sola diria «1 rondas con ganador».
- [LOW, queda] Trends.jsx, Rondas cortas y largas: el aviso de menos de 30 cuenta las jugadas y el parentesis, las que tienen ganador.
- Para la 192: los minimos siguen en rondas jugadas; con muchos ganadores faltando juntos, una fila puede dar veredicto con muy pocas decididas.

Skills del repo: verification-before-completion. De turno: cazar-bugs, data-visualization.
OMC: plan=— · revisión=2 hallazgos LOW (0 arreglados; pasada propia, sin subagentes) · verificación=—

## QA 2027-01-02 sobre 22cb157b

(qa 20270102T0553Z-r6it63) Veredicto: **aprobar**. Con dev 6fcf6d3a adentro. Tres bases: vacía, `seed_demo`, y una mezcla de las dos cosas: la de demo con ganadores al azar y 45 rondas más una partida entera sin ganador, más dos partidas de
`factories.py` (solo yo; dos rivales con el mismo nick; sin bajas). En la mezcla, 52 de mis 209 rondas no tienen ganador, repartidas en los dos lados, todos los mapas y todos los operadores.

- **El denominador es uno:** 127 comparaciones contra una cuenta en SQL aparte (Inicio y sus dos lados, CSV de mapas, operadores, rondas, partidas y compañeros, «De siempre» de cada sitio y la banda de Comparar períodos): 0 distintas.
  A mano: Inicio 91 / 157 = 58,0 % (con la regla vieja, 43,5 %); últimas 5 contra las 5 anteriores, 7/12 = 58,3 % y 17/26 = 65,4 %, banda 17,0. `test_ronda_sin_ganador.py` en verde.
- **Lo demás no se mueve:** `seed_demo` servida por dev y por la rama, 88 respuestas (rutas, 29 detalles, jugadores y 15 CSV): iguales, salvo `rounds_decided`, última columna de 11 CSV.
- **Se ve sobre cuántas:** en Chromium, Inicio «91 de 157 · 52 sin ganador»; una partida «2 de 3 · 4 sin ganador»; la que no tiene ninguna, «7 sin ganador» y un hueco en la tendencia, con su KPR dibujado. Compañeros y Comparar, sin errores.
- **`docs/metricas.md`:** las filas de la lista dicen «con ganador»; la de 1vX no cambia (ficha 192).
- **Bordes:** 32 rutas y 15 CSV, cada uno con 13 juegos de parámetros (`until=foo`, `page=-1`, filtros vacíos, `days` enorme, `min_rounds=abc`, mapa inexistente...), y todos los detalles y perfiles, en las tres bases: 1921 respuestas, ninguna 500
  ni `NaN`; 404 solo en los ids que no existen.
- **Mutaciones:** cinco (banda, sinergia, orden del CSV, 0 % del Coach, «N de M»): caen las cinco.
- **Accesibilidad**, 11 pantallas a 1280 y 390 px: sin errores en consola, contraste mínimo de los textos nuevos 5,21:1, foco visible en todo el recorrido con Tab, ningún control sin nombre. 0 Critical, 0 Major. Tendencias a 390 px mide 915 px con esta
  base, **igual con el código de dev**: no es de esta ficha.
- **Tamaño:** chunk inicial 207,1 kB contra 206,7 kB en dev.

Queda sin frenar el LOW de la revisión: con una sola ronda con ganador el Coach diría «1 rondas con ganador».

`verificar.sh`: VERDE 22cb157b0 (1834 tests backend, 700 vitest, 230 e2e).

Skill de turno: explore-data (el perfil de nulos por lado, mapa y operador dijo que al azar casi no había cortes sin ninguna decidida; por eso se agregó la partida entera).
Skills del repo: validate-data (denominador, `n` y dos valores a mano: sin hallazgos), accessibility-review (0 Critical, 0 Major), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente: los cuatro criterios VERIFIED)

## Verificar en el PC

(nada propio: con los datos de hoy ningun numero cambia; el recorrido con `recompute` esta en la 192)

## Para el humano

(nada: la pregunta ya está respondida)
