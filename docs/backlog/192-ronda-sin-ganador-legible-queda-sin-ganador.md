# 192. Una ronda sin ganador legible queda sin ganador

estado: aprobado
candado: -
rama: claude/equipo-dev/192-ronda-sin-ganador-legible-queda-sin-ganador
tipo: bug
epica: datos-nuevos-del-parser
area: fullstack
prioridad: 1
fuente: segundo tramo de la ficha 191 (ALCANCE.md P14); Benjamin eligio «Sacarla del winrate» el 2027-01-02 03:44 UTC (`## Para el equipo` de ESTADO.md)
archivos: backend/pydissect/ganador.py (nuevo), backend/pydissect/events.py, backend/pydissect/match.py, backend/pydissect/stats.py, backend/replays/analytics/metrics.py, backend/replays/analytics/narrative.py, backend/replays/analytics/aggregates.py, backend/replays/ingest.py, backend/replays/recompute.py, backend/replays/management/commands/recompute.py, backend/tests/test_ganador.py (nuevo), backend/tests/test_recompute_ganador.py (nuevo), backend/tests/test_round_end.py, backend/tests/test_ingest.py, backend/tests/test_clutch.py, backend/tests/test_narrative.py, backend/tests/test_api.py, frontend/src/pages/MatchDetail.jsx, docs/formato-rec.md, docs/metricas.md, README.md
turnos: arquitecto 20270102T0351Z-r6it53 (partio la 191), arquitecto 20270102T0442Z-r6it60, dev 20270102T0622Z-r6it64, revisor 20270102T0649Z-r6it65, qa 20270102T0710Z-r6it66

## PR

## Que gana quien usa la app

Si el replay no dice quién ganó una ronda, la app deja de dársela a un equipo: la ronda se sigue contando en tus bajas, muertes y rating, pero no como ganada ni como perdida, y la partida dice cuáles son.
Lo ya importado se corrige sin los `.rec`.

## Criterios de aceptacion

- [x] **La ronda queda sin ganador.** Donde la 176 deja un ganador supuesto (`winnerSource: "unknown"`) se mira el marcador inicial de la ronda siguiente, si es la `N + 1` de esa partida: si subió
      uno solo, ganó ese, sin aviso. Si no, `my_team_won` queda nulo, `RoundPlayer.won` en falso para los diez, sin `win_condition`, sin posible plant y con `one_vx` en 0 para todos (hoy, sin
      ganador, el 1vX se le da al equipo 0). **No cambia** lo que decide el marcador de la ronda, lo que decide el feed (aunque la ronda siguiente diga otra cosa) ni un replay anterior a Y9S4. El
      aviso deja de decir «su resultado puede estar mal» y dice que esas rondas no cuentan como ganadas ni perdidas; el detalle de la ronda dice que no se sabe quién ganó. Tests.
- [x] **Lo ya importado se corrige sin los `.rec`.** `manage.py recompute` deja cada ronda Y9S4+ igual que `import_replays --force`: ganador o nulo, `won` de los jugadores, `one_vx`,
      condición, posible plant y aviso. `--dry-run` dice cuántas rondas cambian y cuántas quedan sin ganador, y no escribe; correrlo dos veces no cambia nada. Una ronda sin los dos marcadores guardados no se toca. Test
      que compara los dos caminos, con la única diferencia aceptada (plant sin autor ya importado, abajo) fijada aparte.
- [x] `docs/formato-rec.md`, la fila de `recompute` del README, la ayuda del comando y la fila 1vX de `docs/metricas.md` («cuenta el primer equipo») dicen la regla nueva.

## Datos ya importados

- Los winrates se calculan al consultar: el denominador nuevo rige solo, sin migración ni `recompute`. Lo que está guardado es **quién ganó**.
- Hoy toda ronda importada tiene ganador, también las supuestas. Sin `recompute` siguen así, las leídas antes de la 176 y las leídas con ella.
- No hace falta abrir los `.rec`: `Round.score_before` y `score_after` traen los dos marcadores, `Match.code_version` la versión, `Round.teams` y `RoundPlayer` los roles y equipos, y `Event` las bajas y el
  plant leído. Con eso se repite la regla de la 176 más la ronda siguiente. `recompute` hoy toma el ganador de `Round.teams[].won` y solo rehace `one_vx`: hay que sumarle el resto.
- Un borde: si se leyo un plant completo pero no su autor, `pydissect` marca `planted` sin guardar un evento, y desde la base no se ve. Resuelto en `## Diseno`.
- De paso corrige lo que la 176 dejó para `--force`: rondas viejas cuyo ganador desempata el feed.
- Solo cambian las rondas donde no sube exactamente un marcador. Es reversible: `import_replays --force` relee si los `.rec` siguen ahí.

## Fuera de alcance

- El denominador de los winrates y los textos «N de M»: ficha 191.
- El resultado de la **partida** y su marcador, desempatar por una desactivacion leida (P15) y releer una partida desde la app (G11).
- Correr `recompute` solo al actualizar la app: lo corre el usuario, como siempre.

## Notas del arquitecto

Las de r6it53 quedaron dentro de `## Diseno`, salvo el orden de la regla, que cambió; el texto viejo, en `git log`.

## Diseno

(arquitecto 20270102T0442Z-r6it60, sobre dev c5433335) Implementar despues de #191: al reves, las rondas sin ganador contarian como perdidas. Filtros duros: pasa (sin red, dependencias, POST ni
migracion). Lo de abajo corrio en un spike descartado, `recompute` incluido; los numeros, al final.

**Lo que dice la ficha, comprobado en el codigo.** `round_end` deja un ganador supuesto cuando `winnerSource` es `unknown`. `metrics.one_vx` y `pydissect/stats.py` le dan el 1vX al equipo 0 si no hay
ganador. `recompute` no toca `my_team_won`, `won`, condicion, posible plant ni avisos. `score_before`, `score_after`, roles, feed y version estan en la base desde la migracion 0001.

### Orden de la regla (Y9S4+)

1. Marcador de la ronda: sube uno solo. `score`.
2. Eliminacion del feed, solo en bomba, igual que hoy. `feed`.
3. Marcador inicial de la ronda `N + 1`. `next`.
4. Nadie. `unknown`, sin ganador.

**Se corrige la nota anterior, que ponia 3 antes que 2.** Eso cambiaria rondas que hoy decide el feed, algo que Benjamin no pidio, y no hay evidencia de que el feed se equivoque: el unico caso es el
limite que `formato-rec.md` ya acepta (la bomba exploto con el ataque muerto y el plant no se leyo), deducido, nunca visto en un `.rec`. Un test fija que ahi sigue mandando el feed.

La ronda siguiente decide solo si todo esto se cumple: numero `N + 1` exacto (con un hueco no se sabe quien gano cada una); los nombres de los dos equipos en el mismo orden en las dos cabeceras, por si
los indices se cruzaran; y un marcador inicial sube **exactamente 1** y el otro queda igual. Un salto de 2, una baja o un 0-0 por campo ausente no dicen nada.

### Parser

- **`pydissect/ganador.py`**, nuevo, sobre datos planos y sin Django, lo usan `round_end` y `recompute`: `por_marcador(antes, despues)`, `por_eliminacion(equipos, muertos, roles, hubo_plant)` con
  `equipos` = pares (nick, equipo), y `por_ronda_siguiente(antes, siguiente)`. Devuelven 0, 1 o `None`. Reemplazan a `ganador_por_marcador` y `ganador_por_eliminacion` de `events.py`; el filtro de
  modo bomba queda en quien llama.
- **`events.py`**: la parte Y9S4+ de `round_end` pasa a `declarar_ganador(r, winner, source)`: anota `winnerSource`, `won` en los dos equipos y la `winCondition` que el feed apoya, contada ahi mismo
  (ultimo plant, ultima desactivacion, muertes) con las reglas de hoy. Con `None`, los dos en falso y sin condicion. El correctivo `usernameFromScoreboard` y todo lo anterior a Y9S4 no se tocan.
- `mirar_ronda_siguiente(rondas)`: por cada `unknown`, busca la `N + 1` por `roundNumber` (no por posicion: con la 178 puede faltar un archivo) y llama a `declarar_ganador(r, w, "next")`.
  `MatchReader.read` la llama al final. Un `Reader` suelto (`export_round`) no tiene siguiente y queda en `unknown`.
- `read_defuser_timer`: un plant completo sin autor hoy marca `planted` y no agrega nada. Pasa a agregar `DefuserPlantComplete` con `username: ""`. Queda en `Event` sin migracion, `planter` sigue en -1
  y las cuentas de bajas ignoran ese tipo. Sin esto, `recompute` no veria el plant y le daria a la defensa una ronda que el import dejo sin ganador. Una desactivacion sin autor no se agrega.
- `stats.py`: sin ningun equipo con `won`, nadie tiene `1vX`. Asi `test_sin_abandonos_un_teamkill_vale_como_una_muerte_sin_autor` sigue verde sin tocarlo.

### App

- `metrics.py`: `one_vx` con `ganador=None` devuelve todo en 0 (y su docstring). El cierre de `analyse_round` sale a `cierre(winner, jugadores, clock_end, is_bomb)` -> (condicion, certera, posible plant),
  con `jugadores` = pares (equipo, murio); lo usan los dos caminos.
- `ingest.py`: constante `SIN_MARCADOR = "el marcador del replay no dice quién ganó"`, comun a los avisos. El del feed no cambia una letra. El otro, en singular y plural:
  - «En R4 el marcador del replay no dice quién ganó, y tampoco el feed de bajas ni la ronda siguiente: no cuenta como ganada ni como perdida.»
  - «En R2 y R4 …: no cuentan como ganadas ni como perdidas.»
- Detalle: `MatchDetail.jsx` dice «Condición: el replay no dice quién ganó» si `my_team_won` es nulo (hoy quedaria «Condición:  (inferida)»), y `narrative._cierre` abre con ese caso: «El replay no dice quién
  ganó esta ronda.» El chip ya muestra «—», y el texto copiado, «sin resultado».
- `aggregates.py`: `rounds_uncertain_win_condition` pide ademas `my_team_won` no nulo. Si no, «la condición de victoria se infiere» contaria rondas de las que no se infiere nada.

### `recompute`

Por ronda, `_ganador(rnd, siguiente)` -> (ganador, origen):
- **Se rehace** si la partida es Y9S4+, `score_before`, `score_after` y `teams` tienen dos elementos y los dos equipos traen `won`. El orden es el de arriba, con `ganador.py`. Muertos: `target_name` de
  los `Kill` y `actor_name` de los `Death`. Hubo plant: algun `DefuserPlantComplete`, `DefuserDisableStart` o `DefuserDisableComplete`.
- **Si no, no se toca** (origen vacio): `seed_demo` y las factories no guardan `score_after` ni `won`. Su ganador para el 1vX sale de `Round.teams`, como hoy, y si ahi no hay, de `my_team_won` y el
  equipo con `mine` (o `Match.my_team_index`). Sin ese respaldo `test_sin_cambios_lo_dice` cae, y ese test **no** se cambia.
- Lo rehecho escribe `Round.my_team_won`, `win_condition`, `win_condition_certain`, `possible_plant` y `teams[].won`; `RoundPlayer.won` entra a `CAMPOS` y `one_vx` usa ese ganador.
- El marcador siguiente sale de un solo `values_list` de todas las rondas, por (partida, numero); `select_related("match")`. Nada de una consulta por ronda.
- **Avisos**: por partida con alguna ronda rehecha, se sacan los que contienen `SIN_MARCADOR` y en su lugar (o al final si no habia) van los de `avisos_de_ganador`. Los demas quedan en su orden.
- `RecomputeResult` suma `winners_changed` (rondas que cambian), `warnings_changed` (partidas) y `without_winner` (como quedan; no cuenta para `changed`). El mensaje agrega «N rondas (ganador o
  condición), A partidas (avisos)» y «K rondas quedan sin ganador»; conserva «N partidas (resultado)», que un test busca. Todo sigue en la transaccion de hoy.

### Limite aceptado

Una ronda importada **antes** con un plant completo sin autor no dejo rastro en la base. Si ademas el marcador es mudo y el ataque murio entero, `recompute` la da a la defensa por el feed y `--force` no.
La ayuda del comando lo dice; `--force` la corrige si esta el `.rec`. Como el feed va antes que la ronda siguiente, esto vale para cualquier ronda y no solo para la ultima.

### Tests

- `test_ganador.py` (sin base): `test_la_ronda_siguiente_pide_que_suba_uno_solo_y_de_a_uno` (sube 1, suben los dos, salto de 2, baja, 0-0), `test_lo_que_decide_el_feed_no_lo_cambia_la_ronda_siguiente`,
  `test_con_un_hueco_no_se_usa_la_siguiente`, `test_con_los_equipos_cruzados_no_se_usa_la_siguiente`, `test_la_ronda_siguiente_tambien_da_la_condicion`, `test_sin_ganador_nadie_tiene_1vx_en_el_parser`.
- `test_recompute_ganador.py`, con `.rec` de `build_rec` importados: `test_recompute_deja_lo_mismo_que_reimportar`: importa, guarda la foto, rompe la base como la dejaba la regla vieja (ganador supuesto
  en `my_team_won`, `won`, `teams`, 1vX, condicion y aviso), corre `recompute` y exige la foto entera, una ronda por cada origen; `test_es_idempotente`; `test_dry_run_dice_cuantas_y_no_escribe`;
  `test_sin_los_dos_marcadores_no_se_toca`; `test_antes_de_y9s4_no_se_toca`; `test_los_otros_avisos_quedan_en_su_orden`; `test_un_plant_sin_autor_importado_antes_lo_decide_el_feed` (el limite).
- `test_ingest.py`: los nulos, el aviso nuevo en singular y plural, y una ronda decidida por la siguiente sin aviso. `test_narrative.py` y `test_api.py`: la frase y el conteo de `data_health`.
- **Cambian ocho, porque fijan lo viejo** (los unicos que cayeron de 1796): `test_sin_ganador_cuenta_el_equipo_cero_como_r6_dissect` (ahora nadie, con otro nombre),
  `test_avisa_que_rondas_no_traen_ganador_legible`, `test_defuser_con_id_desconocido_no_agrega_eventos` (agrega el plant sin autor) y, en `RoundEndTests`, `test_y9s4_el_origen_del_ganador`,
  `…_ataque_muerto_tras_un_plant_no_desempata`, `…_fuera_de_bomba_no_usa_el_feed`, `…_una_victima_repetida_no_es_un_equipo_muerto` y `…_los_dos_muertos_no_desempata`. Los cuatro ultimos caen porque
  `_mudo` exige un ganador: que pida uno, o ninguno si el origen es `unknown`.
- Frontend: la condicion es una linea sin logica; no lleva modulo ni e2e propio (`seed_demo` no trae rondas sin ganador y no se cambia). Los e2e de siempre, iguales.

### Documentos

- `formato-rec.md`: el parrafo «El marcador no alcanza…» pasa a la regla de cuatro pasos, sin «ganador supuesto»; el limite del plant queda.
- `metricas.md`, fila 1vX: «Sin ganador conocido no hay 1vX (r6-dissect se lo da al primer equipo)».
- README, fila de `recompute`, y la ayuda del comando: tambien rehace quien gano cada ronda desde Y9S4, y el limite.

### Orden

1. Tests de `test_ganador.py` en rojo; `ganador.py`, `events.py`, `match.py`, `stats.py`. 2. `metrics.py`, `ingest.py`, los ocho tests. 3. `recompute` y su test de igualdad. 4. Detalle, narrativa y
`data_health`. 5. Documentos, `npm run build`, puerta completa.

La 178 (disenada, sin rama) toca tambien `match.py`, `ingest.py`, `test_ingest.py` y `formato-rec.md`. No frena: la segunda en entrar fusiona. Si la 178 ya esta, `mirar_ronda_siguiente` va sobre
`self.rounds` despues de saltar los ilegibles, y la lista «R2, R3 y R5» es la funcion que ella saca.

### Que puede romperse (pre-mortem, modo deliberado: reescribe datos importados)

- *`recompute` deja sin ganador rondas buenas.* Solo toca las que tienen los dos marcadores; donde sube uno solo el ganador es el de siempre. `--dry-run` dice cuantas antes, y hay `manage.py backup`.
- *Quien actualiza y no corre `recompute` sigue viendo ganadores supuestos.* El aviso viejo sigue en esas partidas. Va en las notas de la release.
- *Los dos caminos se separan con el tiempo.* Comparten `ganador.py`, `cierre` y `avisos_de_ganador`, y el test de igualdad los compara.
- Un modo sin nombre etiquetado a mano como «Bomb» usaria el feed en `recompute` y no en el import, que mira el ID. Caso de laboratorio; no se cubre.

### Lo medido en el spike

392 partidas al azar (1362 rondas, `.rec` sinteticos de verdad: marcadores mudos o dobles, rondas que faltan, plants con y sin autor, bomba y zona, antes y despues de Y9S4). La misma carpeta importada con dev y
despues `recompute` nuevo, contra importada con el codigo nuevo:
- Iguales en ganador, condicion, posible plant, `won`, 1vX, bajas y equipos 1358 de 1362. Las cuatro restantes son el limite de arriba, y seis partidas difieren en el aviso por lo mismo. Fuera de eso, solo
  falta el evento del plant sin autor en 101 rondas, que no mueve ningun numero.
- Contra dev solo cambian rondas con ganador supuesto: de 443, 149 quedan sin ganador, 154 pasan al otro equipo por la ronda siguiente y 140 conservan el suyo. Las 228 del feed y las 691 restantes, iguales. El
  azar esta cargado a proposito: no dice cuantas hay en una base real.
- Segunda corrida de `recompute`: 0 cambios. Sobre la base nueva: 0 cambios. `--dry-run` anuncia lo mismo que despues escribe.
- No se corrio el frontend ni hay ningun `.rec` real.

Skills: no aplica (el repo ya resuelve parser, importacion y `recompute`).
Skills del repo: testing-strategy (la regla sin base, la igualdad con base, nada nuevo en e2e). De turno: data-modeling-discipline (skillsf99): «nulo» es «no se sabe», con un solo sentido; por eso el plant
sin autor se guarda como evento y no como una clave mas en el JSON de `teams`.
OMC: plan=APPROVE (pasada propia, sin subagentes, modo deliberado, 2 vueltas: la primera heredaba la ronda siguiente antes que el feed y no miraba que los equipos pudieran venir cruzados) · revisión=— · verificación=—

## Implementacion

(dev 20270102T0622Z-r6it64) Como el diseno. Cambiaron los ocho tests que decia el diseno y ninguno mas de los que habia.

**Repetido sobre este codigo** (399 partidas al azar, 1605 rondas de diez jugadores, `.rec` sinteticos, bases propias): importadas con dev y despues `recompute`, contra importadas con esta rama. Iguales 1598;
las siete restantes, y las 26 partidas cuyo aviso difiere, tienen un plant sin autor (el limite aceptado). `--dry-run` no escribio nada (volcado identico) y anuncio lo mismo que despues se escribio: 324 rondas
cambian y 174 quedan sin ganador. Segunda corrida: 0 cambios.

**Sumado por lo que dejo la revision de la 191:**
- Progreso: *Rondas ganadas* no da veredicto si a un periodo le faltan ganadores y le quedan menos de 20 rondas con ganador (10 en cada fila de mapa u operador). El numero y la banda salen igual. Sin ganadores
  faltantes nada cambia: el periodo corto lo sigue cubriendo el aviso de muestra insuficiente. Vale tambien para «Tu forma contra tu historial». Tests: `PocasRondasConGanadorTests`.
- Los dos LOW: el Coach dice «1 ronda con ganador», y el aviso de «Rondas cortas y largas» cuenta las rondas con ganador.

**Desvios y bordes:**
- Un plant sin autor no se le atribuye a un jugador sin nombre en la cabecera (en las dos ramas de version): antes ese evento no existia.
- `recompute` rehace tambien una ronda sin jugadores guardados, como `--force`.
- Si `Round.teams` no dice cual es el tuyo, se usa `Match.my_team_index`, para no dar por perdida una ronda ganada.

**Queda como idea, sin hacer:** los minimos de las senales del Coach (mapa 15, operador 12, sitio y spawn 8, sesion 30) y los avisos «pocas rondas» de las demas tablas siguen en rondas jugadas.

`verificar.sh`: VERDE bfc88756b (1867 tests backend, 701 vitest, 230 e2e).

Skills: no aplica. Skills del repo: test-driven-development (`test_ganador` en rojo por el modulo que faltaba; cuatro de Progreso y Coach y uno de vitest en rojo antes del arreglo), ux-copy,
verification-before-completion. De turno: ux-copy (skillsf99).
OMC: plan=— · revisión=0 hallazgos abiertos (pasada propia, sin subagente) · verificación=—

## Revision 2027-01-02 sobre fa2b2106

(revisor 20270102T0649Z-r6it65) El codigo se miro antes que el diseno y la implementacion. dev no se movio desde la rama. Veredicto: **aprobar**. Ningun CRITICAL, HIGH ni MEDIUM.

**`recompute` sobre una base importada con dev** (generador propio: 150 partidas, 918 rondas de diez jugadores, `.rec` sinteticos con marcador mudo, doble o en cero, huecos, plants sin autor, teamkills, otro
modo y una version anterior a Y9S4). Antes se marcaron partidas excluidas, un perfil de Ubisoft, y mapas y operadores corregidos a mano. Ningun `.rec` real.
- `--dry-run`: la base quedo byte a byte igual y anuncio lo mismo que despues se escribio (257 rondas, 2025 filas de jugador, 129 partidas con aviso, 109 rondas sin ganador).
- Al aplicar solo cambiaron las columnas del resultado de la ronda, `won` y `one_vx` de los jugadores y `warnings`. Las exclusiones, el perfil, los nombres corregidos, los eventos y los marcadores, iguales.
- Segunda corrida: ni una celda distinta.
- Iguales que antes: las 314 rondas con marcador legible, las 86 anteriores a Y9S4 y las 108 que decide el feed sin un plant sin autor.
- Contra reimportar con esta rama: 885 de 918 rondas iguales. Las 33 distintas son todas el limite aceptado (plant sin autor, marcador mudo y un equipo muerto entero segun el feed); en 13 de ellas `recompute` cambia el
  ganador guardado. 51 partidas difieren en el aviso: 30 tienen una de esas rondas y en las otras 21 es el mismo limite con igual ganador (comprobado en las 21).

**Navegador** (1280 y 375 px, dos partidas con una ronda sin ganador y un plant sin autor): pestaña gris, chip «—», «Condición: el replay no dice quién ganó», el resumen lo repite, «2 de 8 · 1 sin ganador» y el
aviso de la partida. Sin errores de consola ni respuestas 4xx o 5xx, tampoco en Resumen, Partidas, Rondas, Tendencias, Coach, Duelos, Operadores, Compañeros y Datos.

**Tests sumados** (eca16149, los cinco pasan): equipos cruzados, muerte sin autor, modo que no es bomba, desactivacion empezada y partida excluida, los cinco en `recompute`. Quitar del codigo cada una de las cuatro
primeras reglas dejaba los tests de ganador, import y `recompute` en verde; ahora cae uno por regla.

**Hallazgos, ninguno frena:**

- [estilo] LOW README.md
  Que pasa: el archivo entero paso de CRLF a LF, y el diff muestra 966 lineas por una sola cambiada.
  Como reproducirlo o por que es cierto: `git diff --stat origin/dev...` contra el mismo diff con `--ignore-space-at-eol`. Cualquier otra rama que toque el README chocaria.
  Arreglo sugerido: devolverle los CRLF, o decir en el PR que el cambio es solo de fin de linea.
- [estilo] LOW frontend/src/pages/MatchDetail.jsx:568
  Que pasa: el plant sin autor sale en la linea de tiempo como «DefuserPlantComplete», en ingles y sin nombre.
  Como reproducirlo o por que es cierto: abrir una ronda con ese evento. El texto crudo ya salia para los plants con autor; lo nuevo es la fila sin nadie.
  Arreglo sugerido: una ficha aparte que traduzca los eventos del defuser («Plantaron el desactivador»).

Un ganador cambiado a mano en `/admin/` se pisa con lo que dice el replay, igual que al reimportar. La app no ofrece esa correccion, asi que no es hallazgo.

`verificar.sh`: VERDE eca161497 (1872 tests backend, 701 vitest, 230 e2e).

Skills: no aplica. Skills del repo: verification-before-completion. De turno: django-patterns (skillsf99), nada que cambiar; react-patterns saltada (el diff es casi todo backend).
OMC: plan=— · revisión=2 hallazgos LOW (0 arreglados; pasadas propias de estandares, intencion y seguridad, sin subagentes) · verificación=—

## QA 2027-01-02 sobre 0c2dbff5

(qa 20270102T0710Z-r6it66) Veredicto: **aprobar**. Generador propio de `.rec` sintéticos 5v5 (150 partidas, 851 rondas, con operadores y roles, marcador mudo o doble, archivos que faltan, plants con y sin autor, partidas anteriores a
Y9S4) y un oráculo escrito aparte, que no usa `ganador.py`. Ningún `.rec` real.

1. **La ronda queda sin ganador.** Import con esta rama contra el oráculo: 0 distintas en ganador y en `won` de las filas de jugador (340 por marcador, 222 por feed, 180 por la ronda siguiente, 49 sin ganador). Las 49, sin condición, sin
   posible plant y con 1vX en 0. Las 60 rondas anteriores a Y9S4, iguales que con dev. Donde el ganador no cambia, ningún 1vX se mueve. Aviso en singular y plural, visto en la pantalla.
2. **Lo importado se corrige sin los `.rec`.** Base importada con dev y después `recompute`: `--dry-run` deja el archivo idéntico (md5) y anuncia lo que después se escribe (141 rondas, 109 partidas con aviso, 45 sin ganador); segunda
   corrida, nada. Contra importar con esta rama, 840 de 851 rondas iguales; las 11 distintas y los 21 avisos distintos son el límite aceptado. En la base de `seed_demo` no toca ningún ganador ni aviso.
   Cortado en el último paso, la base queda como estaba; sin marcadores o sin equipos, la ronda no se toca, y sin jugadores o sin eventos no revienta.
3. **Documentos.** `formato-rec.md`, la fila de `recompute` del README, la ayuda del comando y la fila 1vX de `metricas.md` dicen la regla nueva.

- **Números a mano** contra `/api/overview/`: 364 ganadas y 438 perdidas = 45,4 % sobre 802 (con las 49 como perdidas sería 42,8 %); condición inferida, 427 rondas (476 si contaran las que no tienen ganador).
- **API:** 15 rutas con 7 juegos de parámetros (`until=foo`, `days=0`, filtros vacíos, mapa inexistente), `page=-1` y `page=foo`, los 150 detalles y los CSV, en base vacía, importada y recalculada: ningún 500.
- **Navegador**, 1280 y 375 px: la pestaña se abre con teclado, «Condición: el replay no dice quién ganó» (contraste 5,71:1), el resumen lo repite (10,67:1), «2 de 7 · 1 sin ganador». Sin errores de consola en 10 pantallas. 0 Critical, 0 Major.
- **Mutaciones:** cinco (salto de 2, 1vX al equipo 0, avisos sin rehacer, plant sin autor sin guardar, veredicto con pocas): caen las cinco.
- **Tamaño:** chunk inicial 207,1 kB contra 206,9 kB en dev.
- **Los dos LOW de la revisión:** el README volvió a CRLF (0c2dbff5, el diff es de una línea); el texto crudo del plant queda como idea F37 de `ALCANCE.md`.

`verificar.sh`: VERDE 0c2dbff51 (1872 tests backend, 701 vitest, 230 e2e).

Skill de turno: error-handling-as-design (por ella se probó el corte a mitad de `recompute` y las rondas incompletas).
Skills del repo: validate-data (dos valores a mano, sin hallazgos), accessibility-review (0 Critical, 0 Major), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente: los tres criterios VERIFIED)

## Verificar en el PC

`manage.py backup`, `recompute --dry-run` (dice cuántas rondas quedan sin ganador; si dice 0, el problema no pasa en tus replays), `recompute`, y mirar una partida con aviso.

## Para el humano

(nada: la pregunta ya está respondida)
