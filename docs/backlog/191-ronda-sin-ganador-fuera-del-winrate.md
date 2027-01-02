# 191. Una ronda sin ganador legible no entra al winrate

estado: propuesto
candado: arquitecto 2027-01-02 03:52 UTC (r6it53)
rama: -
tipo: bug
epica: datos-nuevos-del-parser
area: fullstack
prioridad: 1
fuente: ALCANCE.md P14, tramo 2 de la ficha 176; Benjamin eligio «Sacarla del winrate» el 2027-01-02 03:44 UTC (`## Para el equipo` de ESTADO.md)
archivos: -
turnos: po 20270102T0345Z-r6it52

## PR

## Que gana quien usa la app

Si el replay no dice quién ganó una ronda, la app deja de inventarlo: la ronda se sigue contando en tus bajas, muertes y rating, pero no como ganada ni como perdida, y la partida
dice cuáles son. «Rondas ganadas» pasa a ser ganadas / rondas **con ganador** en todas las pantallas; hoy la mayoría divide por todas y unas pocas ya no.

## Criterios de aceptacion

- [ ] **La ronda queda sin ganador.** Donde la 176 deja un ganador supuesto (`winnerSource: "unknown"`), antes se mira el marcador inicial de la ronda siguiente si es la `N + 1` de esa
      partida: si subio uno solo, gano ese. Si no, `my_team_won` queda nulo, `RoundPlayer.won` en falso para los diez, sin `win_condition`, sin posible plant y con `one_vx` en 0 para todos
      (hoy, sin ganador, el 1vX se le da al equipo 0). Lo que deciden el marcador, el feed o un replay anterior a Y9S4 no cambia. El aviso de la partida deja de decir «su resultado puede
      estar mal» y dice que esas rondas no cuentan como ganadas ni perdidas. Tests.
- [ ] **El denominador es uno.** En cada lugar de «Donde se cuenta mal hoy», winrate = ganadas / rondas con ganador, y vacío (no 0 %) si no hay ninguna. Un test recorre todas las rutas y
      todos los CSV con rondas sin ganador en la base y comprueba cada winrate de ronda contra una cuenta aparte, como hace `test_excluir_partida.py` con las excluidas: una ruta nueva
      que divida por todas lo tiene que romper.
- [ ] **Lo demás no se mueve.** Rondas, K/D, KPR, KST, rating (salvo el +0,7 de un 1vX que se cae), supervivencia, aperturas ganadas y presencia siguen sobre todas las rondas. Sin rondas
      sin ganador, ningún número cambia: `seed_demo` y sus e2e quedan iguales. Test.
- [ ] **Se ve sobre cuántas.** «N de M» (Inicio, detalle, Mejor día y Comparar partidas) usa las rondas con ganador como M, y el Inicio y el detalle suman «· K sin ganador» si hay alguna.
      Los CSV ganan `rounds_decided` y conservan los nombres y el orden de las columnas que ya tienen. Una partida sin ninguna ronda con ganador deja un hueco en los gráficos, no un
      punto en 0 %. Compañeros «Por lado» no revienta con rondas y winrate vacío. vitest y e2e.
- [ ] **Lo ya importado se corrige sin los `.rec`.** `manage.py recompute` deja cada ronda Y9S4+ igual que `import_replays --force`: ganador o nulo, `won` de los jugadores, `one_vx`,
      condición, posible plant y aviso. `--dry-run` dice cuántas rondas cambian y no escribe; correrlo dos veces no cambia nada. Una ronda sin los dos marcadores guardados no se toca. Test
      que compara los dos caminos.
- [ ] `docs/metricas.md`, `docs/formato-rec.md` y la fila de `recompute` del README dicen la regla nueva, en las filas de la lista de abajo.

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

- Los winrates se calculan al consultar: el denominador nuevo rige solo, sin migración ni `recompute`. Lo que está guardado es **quién ganó**.
- Hoy toda ronda importada tiene ganador, también las supuestas. Sin `recompute` siguen así, las leídas antes de la 176 y las leídas con ella.
- No hace falta abrir los `.rec`: `Round.score_before` y `score_after` traen los dos marcadores, `Match.code_version` la versión, `Round.teams` y `RoundPlayer` los roles y equipos, y `Event` las bajas y el
  plant leído. Con eso se repite la regla de la 176 más la ronda siguiente. `recompute` hoy toma el ganador de `Round.teams[].won` y solo rehace `one_vx`: hay que sumarle el resto.
- Un borde: si se leyo un plant completo pero no su autor, `pydissect` marca `planted` sin guardar un evento, y desde la base no se ve. El arquitecto dice que hace `recompute` ahi.
- De paso corrige lo que la 176 dejó para `--force`: rondas viejas cuyo ganador desempata el feed.
- Solo cambian las rondas donde no sube exactamente un marcador. Es reversible: `import_replays --force` relee si los `.rec` siguen ahí.

## Fuera de alcance

- El resultado de la **partida** y su marcador.
- Desempatar por una desactivación leída (idea P15) y releer una partida desde la app (G11).
- Cambiar los mínimos de muestra: las filas y los avisos siguen contando rondas, salvo Mejor día y la banda de ruido, donde el `n` es del winrate.
- Correr `recompute` solo al actualizar la app: lo corre el usuario, como siempre.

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

## Implementacion

## Revision

## QA

## Verificar en el PC

`manage.py backup`, `recompute --dry-run` (dice cuántas rondas quedan sin ganador; si dice 0, el problema no pasa en tus replays), `recompute`, y mirar una partida con aviso.

## Para el humano

(nada: la pregunta ya está respondida)
