# 192. Una ronda sin ganador legible queda sin ganador

estado: propuesto
candado: arquitecto 2027-01-02 04:43 UTC (r6it60)
rama: -
tipo: bug
epica: datos-nuevos-del-parser
area: fullstack
prioridad: 1
fuente: segundo tramo de la ficha 191 (ALCANCE.md P14); Benjamin eligio «Sacarla del winrate» el 2027-01-02 03:44 UTC (`## Para el equipo` de ESTADO.md)
archivos: -
turnos: arquitecto 20270102T0351Z-r6it53 (partio la 191)

## PR

## Que gana quien usa la app

Si el replay no dice quién ganó una ronda, la app deja de dársela a un equipo: la ronda se sigue contando en tus bajas, muertes y rating, pero no como ganada ni como perdida, y la partida dice cuáles son.
Lo ya importado se corrige sin los `.rec`.

## Criterios de aceptacion

- [ ] **La ronda queda sin ganador.** Donde la 176 deja un ganador supuesto (`winnerSource: "unknown"`), antes se mira el marcador inicial de la ronda siguiente si es la `N + 1` de esa
      partida: si subio uno solo, gano ese. Si no, `my_team_won` queda nulo, `RoundPlayer.won` en falso para los diez, sin `win_condition`, sin posible plant y con `one_vx` en 0 para todos
      (hoy, sin ganador, el 1vX se le da al equipo 0). Lo que decide el marcador o un replay anterior a Y9S4 no cambia; lo que decide el feed, solo si la ronda
      siguiente dice otra cosa (abajo, «Orden de la regla»). El aviso de la partida deja de decir «su resultado puede
      estar mal» y dice que esas rondas no cuentan como ganadas ni perdidas. Tests.
- [ ] **Lo ya importado se corrige sin los `.rec`.** `manage.py recompute` deja cada ronda Y9S4+ igual que `import_replays --force`: ganador o nulo, `won` de los jugadores, `one_vx`,
      condición, posible plant y aviso. `--dry-run` dice cuántas rondas cambian y no escribe; correrlo dos veces no cambia nada. Una ronda sin los dos marcadores guardados no se toca. Test
      que compara los dos caminos.
- [ ] `docs/formato-rec.md`, la fila de `recompute` del README, la ayuda del comando y la fila 1vX de `docs/metricas.md` («cuenta el primer equipo») dicen la regla nueva.

## Datos ya importados

- Los winrates se calculan al consultar: el denominador nuevo rige solo, sin migración ni `recompute`. Lo que está guardado es **quién ganó**.
- Hoy toda ronda importada tiene ganador, también las supuestas. Sin `recompute` siguen así, las leídas antes de la 176 y las leídas con ella.
- No hace falta abrir los `.rec`: `Round.score_before` y `score_after` traen los dos marcadores, `Match.code_version` la versión, `Round.teams` y `RoundPlayer` los roles y equipos, y `Event` las bajas y el
  plant leído. Con eso se repite la regla de la 176 más la ronda siguiente. `recompute` hoy toma el ganador de `Round.teams[].won` y solo rehace `one_vx`: hay que sumarle el resto.
- Un borde: si se leyo un plant completo pero no su autor, `pydissect` marca `planted` sin guardar un evento, y desde la base no se ve. Resuelto en las notas del arquitecto.
- De paso corrige lo que la 176 dejó para `--force`: rondas viejas cuyo ganador desempata el feed.
- Solo cambian las rondas donde no sube exactamente un marcador. Es reversible: `import_replays --force` relee si los `.rec` siguen ahí.

## Fuera de alcance

- El denominador de los winrates y los textos «N de M»: ficha 191.
- El resultado de la **partida** y su marcador, desempatar por una desactivacion leida (P15) y releer una partida desde la app (G11).
- Correr `recompute` solo al actualizar la app: lo corre el usuario, como siempre.

## Notas del arquitecto

- **Implementar despues de #191.** Al reves, las rondas sin ganador contarian como perdidas.
- La 178 (disenada) toca tambien `match.py`, `ingest.py`, `test_ingest.py` y `formato-rec.md`: si esta en una rama abierta al disenar esta, va detras.

**El borde del plant sin autor, resuelto.** `read_defuser_timer` marca `planted` y, sin jugador, no agrega evento. Pasa a agregar `DefuserPlantComplete` con `username: ""`: queda en `Event` sin migracion, `round_end` sigue con
`planter = -1`, y las cuentas de bajas ignoran ese tipo. `recompute` toma «hubo plant» si la ronda tiene un `DefuserPlantComplete`, `DefuserDisableStart` o `DefuserDisableComplete` (el segundo solo se emite con la bomba
plantada). Lo importado **antes** sin ninguna de esas senales se trata como un `.rec` donde el plant no se leyo: un ataque eliminado entero pierde la ronda, que es el limite que `formato-rec.md` ya acepta. Solo ahi `recompute`
puede diferir de `--force`, que lo corrige si esta el `.rec`; el test que compara los dos caminos fija ese caso aparte y la ayuda del comando lo dice. Tiene que juntarse todo: Y9S4+, marcador mudo, sin ronda siguiente que lo
diga, ataque muerto entero y plant leido sin autor.

**Orden de la regla:** marcador propio, marcador inicial de la ronda `N + 1` (sube uno solo), eliminacion del feed, nulo. La ronda siguiente va **antes** que el feed, y por eso una ronda que hoy decide el feed podria cambiar:
el PO habia escrito que lo del feed no cambiaba, y este punto se aparta. Motivos: es un dato del juego y no una inferencia, Benjamin ya dijo en la 38 que manda la cabecera, y el feed falla si la bomba exploto con el ataque muerto
y el plant sin leer. Ademas deja el borde de arriba solo para la ultima ronda o una con hueco detras.

**Una regla, dos caminos.** La regla va en `pydissect` sobre datos planos (p. ej. `ganador.py`, sin Django); la usan `round_end` y `recompute`. Las rondas mudas se repasan al final de `MatchReader.read`, con la siguiente a mano.
El cierre de `analyse_round` (`win_condition`, `possible_plant`) sale a una funcion que usan los dos. Un aviso se cambia solo si la ronda queda nula; si la decide la siguiente, no hay aviso.

**Lo que `recompute` no debe romper.** `seed_demo` y las factories guardan `teams` sin `won` ni marcadores: esas rondas no se tocan, y su ganador para el 1vX cae a `my_team_won`. Sin ese respaldo el demo pierde sus 1vX
(un spike sin el lo mostro: `test_sin_cambios_lo_dice` cae).

**Spike descartado** del lado de la importacion (regla, ronda siguiente, evento sin autor, 1vX nulo), sin `recompute`. Tests que cambian porque fijan lo viejo: `test_sin_ganador_cuenta_el_equipo_cero_como_r6_dissect`,
`test_avisa_que_rondas_no_traen_ganador_legible`, `test_defuser_con_id_desconocido_no_agrega_eventos`, y en `RoundEndTests` `test_y9s4_el_origen_del_ganador` y los cuatro `test_y9s4_marcador_mudo_…` (ataque muerto
tras un plant, fuera de bomba, una victima repetida, los dos muertos).
Tambien cambia `test_sin_abandonos_un_teamkill_vale_como_una_muerte_sin_autor`: su azar incluye `ganador=None`, donde la referencia da el 1vX al equipo 0. `test_sin_cambios_lo_dice` (`test_recompute.py`) cayo por el
respaldo que falta y **no** se toca: tiene que seguir en verde.

**Premortem, para el plan deliberado:** (1) `recompute` deja sin ganador rondas buenas porque faltan marcadores: no tocar sin los dos guardados; (2) quien actualiza y no corre `recompute` sigue viendo ganadores supuestos: decirlo en
las notas de la release; (3) los dos caminos se separan con el tiempo: el test que los compara.

## Diseno

## Implementacion

## Revision

## QA

## Verificar en el PC

`manage.py backup`, `recompute --dry-run` (dice cuántas rondas quedan sin ganador; si dice 0, el problema no pasa en tus replays), `recompute`, y mirar una partida con aviso.

## Para el humano

(nada: la pregunta ya está respondida)
