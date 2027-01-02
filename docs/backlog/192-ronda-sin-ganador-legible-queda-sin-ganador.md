# 192. Una ronda sin ganador legible queda sin ganador

estado: entregado
candado: -
rama: claude/equipo-dev/192-ronda-sin-ganador-legible-queda-sin-ganador
tipo: bug
epica: datos-nuevos-del-parser
area: fullstack
prioridad: 1
fuente: segundo tramo de la ficha 191 (ALCANCE.md P14); Benjamin eligio «Sacarla del winrate» el 2027-01-02 03:44 UTC (`## Para el equipo` de ESTADO.md)
archivos: backend/pydissect/ganador.py (nuevo), backend/pydissect/events.py, backend/pydissect/match.py, backend/pydissect/stats.py, backend/replays/analytics/metrics.py, backend/replays/analytics/narrative.py, backend/replays/analytics/aggregates.py, backend/replays/ingest.py, backend/replays/recompute.py, backend/replays/management/commands/recompute.py, backend/tests/test_ganador.py (nuevo), backend/tests/test_recompute_ganador.py (nuevo), backend/tests/test_round_end.py, backend/tests/test_ingest.py, backend/tests/test_clutch.py, backend/tests/test_narrative.py, backend/tests/test_api.py, frontend/src/pages/MatchDetail.jsx, docs/formato-rec.md, docs/metricas.md, README.md
turnos: arquitecto 20270102T0351Z-r6it53 (partio la 191), arquitecto 20270102T0442Z-r6it60, dev 20270102T0622Z-r6it64, revisor 20270102T0649Z-r6it65, qa 20270102T0710Z-r6it66, release 20270102T0710Z-r6it66

## PR

Titulo: `[equipo-dev][fullstack] Una ronda que el replay no decide queda sin ganador`. El cuerpo, en el PR. Regla decidida por Benjamin el 2027-01-02. En su PC faltan `manage.py backup`, `recompute --dry-run` y `recompute`.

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

## Fuera de alcance

- El denominador de los winrates y los textos «N de M»: ficha 191.
- El resultado de la **partida** y su marcador, desempatar por una desactivacion leida (P15) y releer una partida desde la app (G11).
- Correr `recompute` solo al actualizar la app: lo corre el usuario, como siempre.

## Diseno

(arquitecto 20270102T0442Z-r6it60) Condensado; el entero, en `git log`.

- **Orden desde Y9S4** (`pydissect/ganador.py`, lo usan el parser y `recompute`): marcador de la ronda; eliminacion del feed, solo en bomba; marcador inicial de la ronda `N + 1`; nadie. La siguiente decide solo si es la `N + 1` exacta, con
  los equipos en el mismo orden, y uno sube exactamente 1 y el otro queda igual. El feed va antes: al reves cambiaria rondas que hoy decide bien.
- Un plant completo sin autor se guarda como `DefuserPlantComplete` con nombre vacio, para que `recompute` lo vea.
- `recompute` solo rehace rondas de Y9S4+ con los dos marcadores y los equipos guardados; comparte `cierre`, `avisos_de_ganador` y `ganador.py` con el import, en una sola transaccion.
- **Limite aceptado:** una partida importada antes con un plant sin autor no dejo rastro. Con el marcador mudo y el ataque muerto entero, `recompute` le da la ronda a la defensa; lo corrige `import_replays --force`.

Skills del repo: testing-strategy. De turno: data-modeling-discipline.
OMC: plan=APPROVE (pasada propia, sin subagentes, modo deliberado, 2 vueltas) · revisión=— · verificación=—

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

(revisor 20270102T0649Z-r6it65) **Aprobar**, sin CRITICAL, HIGH ni MEDIUM. `recompute` sobre 918 rondas sinteticas importadas con dev, con partidas excluidas y correcciones a mano: solo cambia el resultado de las rondas mudas. Cinco tests
de borde sumados (eca16149). El detalle, en `git log`.

- [LOW, arreglado en la QA] README.md habia pasado de CRLF a LF.
- [LOW, queda] MatchDetail.jsx: el plant sin autor sale como «DefuserPlantComplete» en la linea de tiempo. Idea F37 de `ALCANCE.md`.

Skills del repo: verification-before-completion. De turno: django-patterns.
OMC: plan=— · revisión=2 hallazgos LOW (pasadas propias, sin subagentes) · verificación=—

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
- **API:** 13 rutas con 7 juegos de parámetros (`until=foo`, `days=0`, filtros vacíos, mapa inexistente), `page=-1` y `page=foo`, los 150 detalles y los CSV, en base vacía, importada y recalculada: ningún 500.
- **Navegador**, 1280 y 375 px: la pestaña se abre con teclado, «Condición: el replay no dice quién ganó» (contraste 5,71:1), el resumen lo repite (10,67:1), «2 de 7 · 1 sin ganador». Sin errores de consola en 10 pantallas. 0 Critical, 0 Major.
- **Mutaciones:** cinco (salto de 2, 1vX al equipo 0, avisos sin rehacer, plant sin autor sin guardar, veredicto con pocas): caen las cinco.
- **Tamaño:** chunk inicial 207,1 kB contra 206,9 kB en dev.
- **Los dos LOW de la revisión:** el README volvió a CRLF (0c2dbff5, el diff es de una línea); el texto crudo del plant queda como idea F37 de `ALCANCE.md`.

`verificar.sh`: VERDE 0c2dbff51 (1872 tests backend, 701 vitest, 230 e2e).

Skill de turno: error-handling-as-design (por ella se probó el corte a mitad de `recompute` y las rondas incompletas).
Skills del repo: validate-data (dos valores a mano, sin hallazgos), accessibility-review (0 Critical, 0 Major), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente: los tres criterios VERIFIED)

## Verificar en el PC

`manage.py backup`, `recompute --dry-run` (dice cuántas rondas quedan sin ganador; si dice 0, el problema no pasa en tus replays), `recompute`, y mirar una partida con aviso. Límite: las partidas con plant sin autor (`## Diseno`).

## Para el humano

(nada: la pregunta ya está respondida)
