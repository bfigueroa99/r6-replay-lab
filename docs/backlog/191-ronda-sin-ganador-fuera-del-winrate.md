# 191. Una ronda sin ganador legible no entra al winrate

estado: aprobado
candado: release 2027-01-02 06:05 UTC (20270102T0553Z-r6it63)
rama: claude/equipo-dev/191-ronda-sin-ganador-fuera-del-winrate
tipo: bug
epica: datos-nuevos-del-parser
area: fullstack
prioridad: 1
fuente: ALCANCE.md P14, tramo 2 de la ficha 176 (partida: esta es el denominador, la 192 el ganador nulo); Benjamin eligio «Sacarla del winrate» el 2027-01-02 03:44 UTC (`## Para el equipo` de ESTADO.md)
archivos: backend/replays/analytics/aggregates.py, backend/replays/analytics/coach.py, backend/replays/export.py, backend/tests/test_ronda_sin_ganador.py (nuevo), backend/tests/test_aggregates.py, backend/tests/test_export.py, backend/tests/test_mapa_y_sitio.py, backend/tests/test_coach.py, backend/tests/test_sitios_de_partida.py, frontend/src/rondasGanadas.js (nuevo), frontend/src/rondasGanadas.test.js (nuevo), frontend/src/records.js, frontend/src/records.test.js, frontend/src/compararPartidas.js, frontend/src/compararPartidas.test.js, frontend/src/companerosPorLado.js, frontend/src/companerosPorLado.test.js, frontend/src/sitiosDePartida.js (de la 173), frontend/src/sitiosDePartida.test.js (de la 173), frontend/src/components/SitiosDePartida.jsx, frontend/src/duracion.js, frontend/src/duracion.test.js, frontend/e2e/sitios-de-partida.spec.js, frontend/src/components/MapaYSitio.jsx, frontend/src/pages/Duelos.jsx, frontend/src/pages/Trends.jsx, frontend/src/pages/Dashboard.jsx, frontend/src/pages/MatchDetail.jsx, frontend/e2e/partida-sin-rondas.json, docs/metricas.md
turnos: po 20270102T0345Z-r6it52, arquitecto 20270102T0351Z-r6it53, dev 20270102T0450Z-r6it61, revisor 20270102T0509Z-r6it62, dev 20270102T0450Z-r6it61, revisor 20270102T0534Z-r6it62, qa 20270102T0553Z-r6it63

## PR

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

## Donde se cuenta mal hoy

Comprobado sobre `dev` 8a9654eb leyendo el código y midiendo: base de `seed_demo` con ganadores al azar y 39 de 203 rondas sin ganador, 31 rutas y los 15 CSV, contra la misma base sin esas
rondas. Inicio dice 42,9 % donde corresponde 53,0 % (87 de 164), y el Coach muestra «Tu defensa rinde 15 puntos menos que tu ataque», que sin esas rondas no sale.

Backend (`backend/replays/analytics/aggregates.py`), diez cuentas propias:

| cuenta | qué alimenta |
|---|---|
| `derive` (`winrate`, `winrate_after_opening_kill`, `winrate_after_opening_death`), por `totals`, `group_by` y `_fold` | `/api/overview/` (total, ataque, defensa); `/api/trends/`: `by_day`, `by_match` y su `trend`, `by_round_number`, `by_half`, `by_half_opener`, `by_overtime_side`, `by_previous_round`, `by_score_state`, `by_match_point`, `by_round_length`, `by_hour`, `by_weekday`, `by_gamemode`, `by_season`; `/api/operators/`; `sites` y `spawns` de `/api/positioning/`; `/api/sessions/` (`sessions`, `by_position`); `by_stack` de `/api/teammates/`; `/api/compare/`; `/api/players/<id>/` (con, sin y contra él, sus números y sus operadores); `/api/matches/<id>/` (`my_totals`, `map_average`) |
| `desglose_aperturas` | «Aperturas que pesan» del Inicio (las cuatro filas) |
| `personal_records`, `best_day` | «Mejor día» del Inicio. Su mínimo de 20 rondas pasa a ser de rondas con ganador |
| `by_site_side` | «Por mapa y sitio», `/api/rounds/by-site/` |
| `by_operator`, la base del lado | «vs. tu lado» de Operadores |
| `teammate_synergy` | Sinergia, y su diferencia contra tu total |
| `teammate_synergy_by_side` | «Por lado» de Sinergia y «Tú, con todos» |
| `first_teammate_death` | «Primero de tu equipo en caer» (tres winrates) |
| `teamkills` | winrate de las rondas con y sin teamkill |
| `rounds_vs_operator` | «Ganas la ronda» y «vs. promedio» de Duelos (`faced`) |

- **Banda de ruido**: `COMPARE_METRICS` y `_corte_por_periodo` usan `rounds` como tamaño de muestra del winrate; tiene que ser el de rondas con ganador, o Progreso y Forma dan veredictos de más.
- **Coach** (`coach.py`): `_round_flow`, `_sesiones` y `_form` dividen `rounds_won / rounds` por su cuenta. `_sides`, `_maps`, `_sites`, `_operators` y `_spawns` heredan el winrate. `_maps` y
  `_opening_duels` escriben `or 0`: con un lado o unas aperturas sin ganador dirían «0 %».
- **1vX**: `metrics.one_vx` sin ganador toma el equipo 0. De ahí salen el rating, `clutch_pct`, la lista de clutches, el scoreboard, el resumen de la ronda («cerraste un 1vX») y el tipo «Ganaste un
  1vX» del buscador.
- **CSV** de `/api/export/`: `maps` (también `attack_winrate` y `defense_winrate`), `sites`, `spawns`, `operators`, `rounds`, `days`, `matches`, `sessions`, `session_positions`, `teammates` y
  `faced_operators`. `clutches` trae de más los 1vX del punto anterior. `nemesis` y `duel_operators` son winrate de duelos: no cambian. `round_players` ya deja `won` vacío.
- **Interfaz**: `Dashboard.jsx` («N de M»), `MatchDetail.jsx` (ídem), `records.js` (Mejor día), `compararPartidas.js` (`rondasPorLado`), el texto de ayuda de `MapaYSitio.jsx`, y `companerosPorLado.js`, que
  hace `winrate.toFixed` con solo mirar que haya rondas.
- **`docs/metricas.md`**, filas que definen la regla o dicen lo contrario: Rondas ganadas (winrate); Última ronda antes del cambio de lado («al revés que en las tablas de mitades…»); Duración de la
  ronda; Mejor día; Winrate tras ganar y tras perder la apertura; Aperturas limpias, devueltas y vengadas; Winrate cuando caes primero; Ganas la ronda (contra un operador); vs. promedio;
  Teamkills («cuenta como no ganada»); 1vX («cuenta el primer equipo»); Por mapa y sitio («baja el winrate»); vs. tu lado; Compañero; Compañero por lado; Rondas en ataque / defensa: n de m;
  Cambio por mapa y operador, Forma contra tu historial y la sección de la banda de ruido (el `n`). Las que dicen «las de siempre» (mitades, prórroga, marcador, match point, hora, modo,
  temporada, sesión, grupo, contra tu media, tendencia) heredan la definición.

Ya lo hacen bien y no se tocan: buscador de rondas, primera baja por mapa, cuándo llega la apertura, última ronda antes del cambio, cómo se cierran tus rondas, rondas perdidas sobreviviendo, operador
por sitio, repetir o cambiar (sitio, spawn, operador), apertura de defensa, estado al morir y al matar, quién cierra, ventaja tirada, clutches (intentos y conversión), rondas sin ti, fases de la
ronda, tira de rondas, resumen copiado, y todo winrate de **partida** (`Match.won`).

## Datos ya importados

Los winrates se calculan al consultar: el denominador nuevo rige solo, sin migración ni `recompute`. Corregir **quién ganó** en lo ya importado es la ficha 192.

## Fuera de alcance

- Dejar una ronda sin ganador, `recompute`, el 1vX sin ganador y el texto del aviso: ficha 192.
- El resultado de la **partida** y su marcador.
- Desempatar por una desactivación leída (idea P15) y releer una partida desde la app (G11).
- Cambiar los mínimos de muestra: las filas y los avisos siguen contando rondas, salvo Mejor día y la banda de ruido, donde el `n` es del winrate.

## Notas del PO

- Implementar despues de #176: usa `winnerSource`, `ganador_por_eliminacion` y `avisos_de_ganador`, que llegan con su PR #192.
- Si cuando se tome ya esta en dev la 173 (Sitios de esta partida), entran tambien su `sitios_de_partida` («De siempre»), su fila de `metricas.md` y `textoHistorial`, que hace `winrate.toFixed`. La
  tabla de la 181 ya pide ganador conocido. La 178 toca tambien `ingest.py`.
- Las dos mitades van juntas o en este orden: primero el denominador (con los datos de hoy no mueve ningun numero) y despues el ganador nulo y `recompute`. Al reves, las rondas sin
  ganador contarian como perdidas. Si no cabe en un turno de Dev, el arquitecto la parte por ahi.
- Spike descartado, para medir: con esas diez cuentas y la banda cambiadas, los winrates de ronda dan lo mismo que sin esas rondas, salvo los cortes donde quitarlas cambia cual es la primera o la
  anterior. De los 1770 tests caen 3: `DeriveTests.test_porcentajes_y_ratios` (fila armada a mano), `test_una_ronda_sin_ganador_cuenta_en_rondas_y_no_en_perdidas` (fija la regla vieja) y
  `test_el_detalle_de_una_partida_sin_rondas_responde_200` (claves nuevas en `partida-sin-rondas.json`). Faltan contar `test_sin_ganador_cuenta_el_equipo_cero_como_r6_dissect` y
  `compararPartidas.test.js`, que tambien fijan la regla vieja y cambian con ella.

## Diseno

Implementar despues de que #173, #177 y #181 se mergeen: pisan `aggregates.py`, `MatchDetail.jsx`, `metricas.md` y `partida-sin-rondas.json`. La 176 ya esta en `dev` (#192, b18b801f).

Comprobado contra `dev` b18b801f con un spike descartado del backend (`aggregates.py` y `export.py`): las diez cuentas de la tabla, la banda, el Coach y `companerosPorLado` son como dice la ficha. No se
corrio nada del frontend, ni los cambios del Coach.

### Backend

`aggregates.py`, una sola definicion: `_CON_GANADOR = Q(round__my_team_won__isnull=False)` antes de `AGGREGATES`.

1. `AGGREGATES` suma `rounds_decided`, `opening_kills_decided` y `opening_deaths_decided` (`Count("id", filter=...)` con `_CON_GANADOR`). Son conteos: `_fold` los suma solo.
2. `derive`: `winrate = _pct(rounds_won, rounds_decided)`. Los dos winrates tras apertura dividen por los otros dos conteos, que salen de la fila con `pop` (no van a la respuesta ni al CSV). La fila
   siempre lleva `rounds_decided`; si no vino, 0 y winrate `None`: nunca caer a `rounds` en silencio.
3. `desglose_aperturas`: los denominadores salen de la misma agregacion sobre `qs.filter(_CON_GANADOR)`.
4. `personal_records`, `best_day`: minimo, orden y valor con `rounds_decided`, y la clave en la respuesta.
5. `by_site_side` (con la 173 es `_por_sitio_y_lado`, que tambien alimenta `sitios_de_partida`), `teammate_synergy`, `teammate_synergy_by_side` y `teamkills`: su conteo `_CON_GANADOR`, y divide por el.
6. `by_operator`: la base del lado con `rounds_decided`; se borran `decidida` y `decididas`, que ya sobran.
7. `first_teammate_death` y `rounds_vs_operator` cuentan en Python: leen `round__my_team_won` en vez de `won` (ganada = `is True`, decidida = `is not None`). La segunda expone `rounds_decided` en base y filas.
8. `COMPARE_METRICS` (winrate) y `_ruido` en `_corte_por_periodo`: la muestra es `rounds_decided`.

Los minimos (`enough_sample`, `min_rows`, `low_sample`) siguen contando `rounds`, salvo Mejor dia.

`export.py`: `_ULTIMAS = ("rounds_decided",)` y `_columnas` la pone siempre al final. Sin eso caeria en el medio y correria las columnas de quien lee el CSV por posicion.

`coach.py`:
- `_round_flow`, `_sesiones` y `_form` dividen por la suma de `rounds_decided` y devuelven `[]` si un lado de la comparacion no tiene ninguna. No conservar `max(suma, 1)`: daria 0 % y una senal falsa.
  `_form` sin winrate base, `[]`. Lo mismo `_spawns`, que hoy hace `overall.get("winrate") or 0`. `sample` y los minimos siguen en `rounds`.
- `_maps`: un lado sin winrate se escribe «—», no «0%». `_opening_duels`: la frase de los dos winrates sale solo si existen los dos.
- `_sides`, `_sites` y `_operators` heredan; comprobar que una fila con winrate `None` se salta y no se compara (`None < x` revienta).

### Frontend

- `rondasGanadas.js`: `textoRondas(fila)` da `«N de M»` con M = `rounds_decided`, mas ` · K sin ganador` si `rounds > rounds_decided`; con 0 decididas y K > 0, solo `K sin ganador`; sin rondas, lo que
  muestra hoy. Lo usan el `Stat3` «Rondas ganadas» de `Dashboard.jsx` y el `Mini` de `MatchDetail.jsx`. `records.js` dice `N de M` con `rounds_decided`.
- `compararPartidas.js`, `rondasPorLado`: `total` suma solo rondas con ganador; cambia su comentario.
- `companerosPorLado.js`: `textoCeldaLado` con winrate `null` y rondas da `— (n)`; `textoTuLado` salta el lado sin winrate. `sitiosDePartida.js` (173), `textoHistorial`: mismo caso, `— de N`, sin `toFixed`.
- `MapaYSitio.jsx`: la ayuda pasa a «Ganadas sobre rondas con ganador».
- Graficos: nada que cambiar por lectura del codigo (ningun `connectNulls`, `null` deja hueco).
- `partida-sin-rondas.json`: suma `rounds_decided: 0` donde la respuesta lo trae.

### `docs/metricas.md`

Rondas ganadas define el denominador; las demas lo nombran. Lista: la de «Donde se cuenta mal hoy», menos 1vX, mas la fila de la 173. La seccion Progreso (banda de ruido) dice que el `n` del winrate es de rondas
con ganador. Seccion Datos: `rounds_decided`, ultima columna de los CSV que traen winrate de rondas.

### Tests

Backend, `test_ronda_sin_ganador.py`, sobre `_ConPartidaX` de `test_excluir_partida.py`:
- `test_ningun_winrate_cuenta_las_rondas_sin_ganador`. A cada partida le agrega **al final** 4 rondas sin ganador (los dos lados, una apertura ganada y una perdida por lado, sin eventos ni bajas, solo con jugadores
  que ya estan en esa partida). Captura todas las rutas, los detalles, `compare/?against=rest&n=2` y todos los CSV; borra esas rondas, captura otra vez y exige el mismo valor en cada winrate de ronda.
  Identificar las filas por sus claves y el mapa por `map_id`, no por la etiqueta. `opening_winrate` queda afuera: es de duelos. En el spike: 929 winrates comparados (583 no nulos), 0 distintos con el arreglo; con el
  codigo viejo, rojo en casi todas las rutas. Que falle tambien si compara pocos no nulos (menos de 400), para que no pase vacio.
- **Ese test no ve cuatro cuentas** (revertida cada una, siguio verde): Mejor dia, el winrate de las rondas **con** teamkill, las **filas** de `rounds_vs_operator` y la banda de `_corte_por_periodo`. Cada una
  lleva su test directo: `test_mejor_dia_pide_veinte_rondas_con_ganador`, `test_teamkills_divide_por_rondas_con_ganador`, `test_contra_un_operador_divide_por_rondas_con_ganador`,
  `test_la_banda_de_un_corte_usa_las_rondas_con_ganador`.
- `test_sin_ninguna_ronda_con_ganador_el_winrate_queda_vacio`: toda la base sin ganador, ninguna ruta revienta y ningun winrate es 0.
- `test_lo_demas_sigue_sobre_todas_las_rondas`: `rounds`, KPR, KST, supervivencia y aperturas incluyen las agregadas.
- `test_coach.py`: `test_sin_rondas_con_ganador_no_hay_senal_de_rondas_ni_de_sesion_ni_de_forma` y `test_un_mapa_sin_ganador_en_un_lado_no_dice_cero`.

Cambian porque fijan la regla o las claves viejas (son cinco, no tres): `DeriveTests.test_porcentajes_y_ratios`, `test_csv_de_partidas_dice_la_version` (pedia `map_version` ultima: ahora penultima), `test_api_rounds_by_site`,
`test_una_ronda_sin_ganador_cuenta_en_rondas_y_no_en_perdidas` (50.0 -> 100.0, y el nombre sigue valiendo) y `test_el_detalle_de_una_partida_sin_rondas_responde_200` (por el JSON). Ningun otro de los 1783.

vitest: `rondasGanadas.test.js` (todas con ganador, algunas, ninguna, sin rondas), `records`, `companerosPorLado` y `sitiosDePartida` con winrate `null`, y «una ronda sin ganador cuenta en el total y no en las ganadas» de
`compararPartidas.test.js`, que pasa a no contar en el total. e2e: los de siempre, sin cambiar un numero (`seed_demo` no trae rondas sin ganador); no hace falta pantalla nueva.

### Orden

1. Test guardia en rojo; `aggregates.py`; los cuatro directos. 2. `export.py` y los cinco tests que cambian. 3. Coach. 4. Frontend y vitest. 5. `metricas.md`, `npm run build`, puerta completa.

### Que puede romperse

- Una cuenta nueva de la 173 o la 181 que divida por todas: la ve el guardia, salvo que caiga en los puntos ciegos de arriba. Buscar `_pct(` con `rounds_won` o `won` al terminar.
- Una fila armada a mano sin `rounds_decided` da winrate vacio. Es a proposito.
- Costo: tres conteos mas por agregacion. `/api/trends/` con `seed_demo`, el mejor de 9: 239 ms antes, 261 ms despues.

### Verificacion manual

Con `seed_demo`, Inicio y un detalle se ven igual que antes. Despues, en una copia de la base, dejar nulo `my_team_won` de dos rondas de una partida (y `won` en falso a sus jugadores): el detalle dice «N de M · 2 sin
ganador» y Compañeros, Comparar y Tendencias abren sin errores en consola. Orden de magnitud: con 35 de 203 rondas sin ganador, el Inicio pasa de 36,9 % a 44,6 % (75 de 168).

Skills: no aplica (el repo ya trae el precedente, `test_excluir_partida.py`).
Skills del repo: statistical-analysis (denominador y `n` de la banda), testing-strategy (reparto de arriba). De turno: validate-data (denominador, doble calculo y mutaciones, de donde salen los cuatro tests directos).
OMC: plan=APPROVE (pasada propia, sin subagentes, 2 vueltas: la primera confiaba en el guardia solo, y las mutaciones mostraron cuatro cuentas que no ve) · revisión=— · verificación=—

## Implementacion

(dev 20270102T0450Z-r6it61) Como el diseno, sobre `dev` 6fcf6d3a, con la 173, la 176, la 177 y la 181 adentro. Sin migracion ni `recompute`.

- **Rojo antes:** el guardia daba 451 winrates distintos con el codigo viejo; 0 con el arreglo. Los directos, los de `test_coach.py` y los 6 de vitest, vistos en rojo.
- **Mutaciones:** 17 denominadores de `aggregates.py` vueltos de a uno a la regla vieja: los 17 caen en `test_ronda_sin_ganador.py`. Este guardia tambien ve teamkills y las filas contra un operador; Mejor dia y la banda de un corte
  solo caen en su test directo.
- **Ningun numero de hoy cambia:** `seed_demo` (29 partidas, 203 rondas), 82 respuestas (rutas, detalles, jugadores y los 15 CSV) contra `dev`: iguales, salvo la clave `rounds_decided`, ultima columna de 11 CSV.
- **En la app**, con 32 de 203 rondas sin ganador en una copia de la base: 13 pantallas sin errores en consola; Inicio «101 de 171 · 32 sin ganador», el mismo 101 de 171 que Rondas; una partida sin ninguna con ganador dice «7 sin
  ganador» y en Comparar sale `—`. A 390 px no desborda.

Desvios y agregados:
- El guardia pide solo las rutas de `COMPARADAS` que la red de excluidas no pide (`reverse`), asi que una ruta nueva entra sin tocarlo. Falla si una fila con winrate no tiene clave que la nombre: se agrega a `_IDENTIDAD`.
- Cambian seis tests viejos y no cinco: se suma `test_mismo_winrate_que_por_mapa_y_sitio`, de la 173 (33.3 -> 50.0).
- `synergy_by_side` no expone `rounds_decided`: la pantalla no lo usa.
- Sitios de esta partida: `— de N` va sin `*`, y la nota del `*` no sale por esa fila.
- Coach, dos textos que cambian tambien con datos de hoy, en casos raros: el peor mapa con un lado **nunca jugado** dice «—» y no «0%», y Duelos de apertura calla los dos winrates si no ganaste (o no perdiste) ninguna.
- `metricas.md`: se corrigio tambien la fila «Última ronda antes del cambio de lado», que decia que las otras tablas la toman como perdida.

No se hizo: dejar nula una ronda, `recompute`, el 1vX y su fila (ficha 192).

`verificar.sh`: VERDE 8b5044dbb (1830 tests backend, 696 vitest, 230 e2e); despues solo cambio esta ficha.

Skills: no aplica. Skill de turno: testing-with-discernment (reserva; accessibility no calzaba).
Skills del repo: test-driven-development (rojo de arriba), ux-copy (textos de «sin ganador», los mismos del buscador de Rondas), verification-before-completion. modern-web-guidance: no aplica, no hay HTML ni CSS nuevo.
OMC: plan=— · revisión=0 hallazgos (pasada propia sobre el diff, sin subagente) · verificación=—

### Hallazgos de la revision (dev 20270102T0450Z-r6it61, 2027-01-02)

Los dos MEDIUM y los tres LOW se reprodujeron y estan arreglados en 334989d5. Los tests del MEDIUM, los de rondas finales y los de las filas del Coach se vieron en rojo antes.

- **Sitios de esta partida**: `history` trae `rounds_decided` y «De siempre» dice «50% de 6 · 10 sin ganador» (solo «3 sin ganador» si no hay otras; ya no «— de 3»). El `*` y su minimo de 15 siguen sobre las jugadas; la ayuda y la nota ahora lo dicen («rondas jugadas»).
- **Coach, fatiga y rondas finales**: «50% sobre 20 rondas con ganador». Si todas tienen ganador dice «N rondas», como antes. `sample` y los minimos no cambian: «muestra: N rondas» sigue contando las jugadas.
- **Duelos**: «ganas el 57% de las 162 con ganador»; la aclaracion no sale si son todas. Sin prueba de pantalla propia: la frase esta en `rondasGanadas.test.js`. **Ruido** de Tendencias: «con las rondas con ganador de esta fila» (texto de ayuda, sin test).

El mismo error en otros lados, tambien arreglado:
- Coach: mapa fuerte, sitio debil, operador debil y spawn debil (`_rondas_del_winrate`, una sola funcion para las seis senales).
- Tendencias, Rondas cortas y largas: el parentesis de «57% (203)», en la tabla y en el CSV, es el de las rondas con ganador.

Revisados y sin cambio: mapa debil dice «rondas jugadas»; operador fuerte pone las rondas junto a los kills por ronda, que si salen de todas; Companeros por lado aclara en la ayuda y en `metricas.md` que son las jugadas; Operadores por sitio ya cuenta solo rondas con ganador; las tablas con columna «Rondas» aparte.

En la app, con 41 de 203 rondas sin ganador: detalle, Duelos, Tendencias y Coach a 1280 y 390 px, sin errores de consola. Aparte, no es de esta ficha: Tendencias a 390 px mide 843 px de ancho, **igual que con el frontend de dev**.

`verificar.sh`: VERDE 334989d55 (1833 tests backend, 700 vitest, 230 e2e); despues solo cambio esta ficha.

Skill de turno: testing-with-discernment, la misma del turno.
Skills del repo: test-driven-development, verification-before-completion.
OMC: plan=— · revisión=— (la hace otro contexto) · verificación=—

## Revision

2027-01-02 sobre 37882904, con dev 6fcf6d3a adentro (revisor 20270102T0509Z-r6it62). Veredicto: **corregir antes de entregar**, por el primer hallazgo. Ningún winrate divide por el denominador viejo; lo que queda
viejo son dos textos que dicen de cuántas rondas sale el porcentaje. Con los datos de hoy no se ve (toda ronda tiene ganador): se vería con la 192.

- [bug] [MEDIUM] frontend/src/sitiosDePartida.js:21, backend/replays/analytics/aggregates.py:421 (`sitios_de_partida`) y backend/replays/analytics/coach.py:733 (`_sesiones`)
  Que pasa: el porcentaje ya sale de las rondas con ganador, pero el «de N» o «sobre N» de al lado sigue contando todas.
  Como reproducirlo: (a) un sitio con 3 ganadas, 3 perdidas y 10 sin ganador, visto desde otra partida: `history` da `rounds: 16, winrate: 50.0` y «De siempre» dice «50% de 16»; son 3 de 6. La ayuda de la columna dice «de
  cuántas rondas sale», y `metricas.md` («Sitios de esta partida») también. Es el «N de M» del detalle que pide el tercer criterio. (b) Dos partidas de 16 ganadas y cinco de G P – – G P – – en una sesión: el Coach dice «De la
  3a en adelante: 50% sobre 40»; son 20 con ganador.
  Arreglo sugerido: (a) `history` suma `rounds_decided` (`_por_sitio_y_lado` ya lo cuenta) y `textoHistorial` lo usa de M, con las sin ganador aparte como `textoRondas`; el `— de N` y el `*`, a decidir con eso, sin cambiar el
  mínimo. (b) Decir las rondas con ganador en la frase; `sample` y el mínimo de 30 siguen en `rounds`.
  Tests a agregar: en `test_sitios_de_partida.py`, (a) con `history["rounds_decided"] == 6`; en `sitiosDePartida.test.js`, que con 16 rondas y 6 con ganador el texto no diga «50% de 16»; en `test_coach.py`, sobre
  `test_las_senales_de_rondas_de_sesion_y_de_forma_dividen_por_las_que_tienen_ganador`, `assertIn("50% sobre 20", find(payload, "fatiga-sesion")["detail"])`. Los tres fallan hoy.
- [estilo] [LOW] coach.py:679 (`rondas-finales`, «50% (N rondas)»), Duelos.jsx:230 («contra tus N rondas … ganas el X%») y Trends.jsx:87 (ayuda de Ruido, «con las rondas de esta fila»)
  Que pasa: el mismo roce, más suave: N cuenta rondas jugadas y no dice que el porcentaje salga de ellas; la ayuda de Ruido debería decir «con ganador». No frena; conviene en la misma pasada.

Qué se comprobó, con método distinto al del guardia:
- **Una ronda sin ganador no puede valer lo mismo que una perdida.** `seed_demo` con ganadores al azar y 47 de 203 rondas marcadas; la misma base con esas rondas nulas, ganadas y perdidas. Todas las rutas sin parámetro, con
  cinco variantes de filtros, los detalles, los perfiles, Comparar períodos y los 15 CSV: 4463 números dependen del resultado. Los que dan igual nulo que perdida son conteos de ganadas, y los cortes por la ronda
  anterior, donde sin ganador no abre par. Ningún winrate, salvo una banda de ruido que coincide al redondear (18,8). Entran la 173 (sitios) y la 181 (`by-alive`, que ya pide ganador); la 177 no trae porcentajes.
- **Cuenta fila a fila:** 308 filas con ganadas, rondas con ganador y winrate: 0 no cierran.
- **Mutaciones propias:** siete denominadores vueltos a la regla vieja (sitios de la partida, por lado, contra un operador, primero en caer, vs. tu lado, banda de un corte, Coach): caen los siete.
- **En la app** (Chromium, 1280 px), con 47 de 203 sin ganador y con las 203: 12 pantallas abren sin errores en consola ni NaN. Inicio «97 de 156 · 47 sin ganador», los mismos números que Rondas.
- **`metricas.md`** contra el código, fila por fila: coincide, salvo «Sitios de esta partida» (arriba). 1vX queda para la 192. Archivos del diff: todos en `archivos:`. Sin `print`, `console.log` ni tildes en identificadores.

Para la 192, no es hallazgo (los mínimos están fuera de alcance aquí): las filas y los avisos siguen contando rondas jugadas. Con 10 rondas por período y una sola con ganador en cada uno, 100 % contra 0 % da banda 0,0 y veredicto
«mejor». Solo importa si faltan muchos ganadores juntos.

`verificar.sh`: VERDE ee8fa2e9e (1830 tests backend, 696 vitest, 230 e2e); después solo cambió esta ficha.

Skill de turno: cazar-bugs (su clase «Consistencia», el mismo número por dos caminos, llevó a comparar el texto con la cuenta).
Skills del repo: verification-before-completion.
OMC: plan=— · revisión=2 hallazgos (0 arreglados; pasada propia de los dos ejes, sin subagentes) · verificación=—

### Segunda pasada

2027-01-02 sobre e99b7c66 (código 334989d5), con dev 6fcf6d3a adentro (revisor 20270102T0534Z-r6it62, el mismo contexto de la primera: el playbook separa implementar, revisar y probar, y `independencia.sh --puedo revisor` da sí).
Veredicto: **aprobar**.

- **Hallazgos de la primera pasada:** resueltos los dos textos MEDIUM y los tres LOW. «De siempre» dice «40% de 10 · 3 sin ganador*», igual que la API (13 jugadas, 10 con ganador); Duelos, «ganas el 52% de las 157 con ganador».
  `metricas.md` dice lo mismo que el código en las tres filas que cambiaron.
- **Lo que se sumó:** 60 bases con ganadores al azar (de 0 a 36 % sin ganador) contra una cuenta aparte sobre las filas. Mapa fuerte, sitio, operador y spawn débil, y rondas finales: 232 textos, 182 con rondas sin ganador, 0 distintos.
  Rondas cortas y largas: 720 celdas (jugadas, con ganador y winrate), 0 distintas; la tabla y el CSV bajado en el navegador dicen los mismos paréntesis (93, 64, 157). La fatiga de sesión no salió con esas bases: la cubre su test.
- **Mutaciones:** tres; cayeron dos. Quitar `rounds_decided` de la API de duración dejaba verde la suite de backend: se agregó `test_cada_celda_dice_de_cuantas_rondas_con_ganador_sale_su_winrate`, que ahora la ve.
- **En la app**, con 46 de 203 sin ganador: detalle (dos), Duelos, Tendencias, Coach y Comparar a 1280 y 390 px, sin errores en consola. A 390 px solo Tendencias pasa del ancho (843 px); según el dev es igual en `dev`, y aquí no se volvió a medir.

Dos LOW que no frenan:
- [estilo] [LOW] coach.py:445 (`_rondas_del_winrate`): con una sola ronda con ganador diría «1 rondas con ganador». Hace falta una fila de 8 o más jugadas con una sola decidida. Arreglo sugerido: singular.
- [estilo] [LOW] Trends.jsx:1054: el aviso «alguna celda tiene menos de 30 rondas» cuenta las jugadas y el paréntesis ya no: una celda puede decir «(28)» sin aviso. El mínimo está fuera de alcance; bastaría «rondas jugadas», como en Sitios.

`verificar.sh`: VERDE 3e585f35a (1834 tests backend, 700 vitest, 230 e2e); después solo cambió esta ficha.

Skill de turno: data-visualization (a medias). Skills del repo: verification-before-completion.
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
