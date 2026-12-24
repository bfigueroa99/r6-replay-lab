# 176. Una ronda no tiene ganador si el marcador no lo dice

estado: aprobado
candado: -
rama: claude/equipo-dev/176-ganador-inventado-si-el-marcador-no-lo-dice
tipo: bug
epica: datos-nuevos-del-parser
area: parser
prioridad: 1
fuente: ALCANCE.md P2 y P11 (issues #130, #133 y #134 de r6-dissect); repro del PO sobre dev b17f188d en `round_end`
archivos: backend/pydissect/events.py, backend/pydissect/match.py, backend/replays/ingest.py, backend/tests/test_round_end.py, backend/tests/test_ingest.py, docs/formato-rec.md
turnos: po 20261224T0123Z-r6it38, arquitecto 20261224T0128Z-r6it39, dev 20261224T0137Z-r6it41, revisor 20261224T0129Z-r6it40, qa 20261224T0210Z-r6it43

## PR

## Que gana quien usa la app

El winrate de rondas deja de sumar victorias y derrotas que el replay no dice. Hoy, desde Y9S4, si el marcador de la cabecera no sube para nadie la
ronda se le da al equipo 1, y si sube para los dos, al equipo 0: sale como ganada o perdida, sin aviso.

## Criterios de aceptacion

- [x] Y9S4+: si sube solo un marcador, gana ese equipo, como hoy. Los tests de `test_round_end.py` siguen verdes sin tocarlos.
- (al tramo 2, idea P14; ver `## Diseno`) Si ningun equipo murio entero, la ronda queda sin ganador. En este tramo conserva el ganador de hoy y la partida lo avisa.
- [x] En esos dos casos, si el feed muestra a un solo equipo muerto entero, gana el otro por eliminacion. Test.
- (al tramo 2, idea P14) Una ronda sin ganador no le da un 1vX a nadie.
- [x] La partida guarda en `warnings` que rondas no traen un ganador legible, y el detalle, que ya muestra esos avisos, lo dice con tildes. Test.
- [x] Antes de Y9S4 nada cambia. `docs/formato-rec.md` dice cuando el marcador no alcanza.

## Fuera de alcance

- El marcador y el resultado de la **partida**: siguen saliendo de la cabecera de la ultima ronda.
- Corregir lo ya importado sin releer los `.rec` (`recompute` no los abre; idea G11).
- Leer el kill feed con un formato nuevo (ideas P4 y P5).

## Notas del PO

- Reproducido en dev b17f188d con `.rec` sinteticos de Y11S3 y «YOUR TEAM» como equipo 1: 1-1 -> 1-1 y 1-2 -> 1-2 salen **ganadas**; 0-0 -> 1-1 sale
  **perdida**. `round_end` solo mira si subio el equipo 0 y le da el resto al 1.
- No contradice la decision del humano en la 38 («sigue mandando la cabecera»): manda cuando dice algo. Esto es cuando no dice nada.
- Los reportes de afuera son de archivos reales de Y11S3 e Y11S4, sobre r6-dissect: los dos equipos como ganadores en 3 de 5 rondas y la ultima ronda sin
  ganador. **No esta comprobado que la causa sea el marcador** ni que pase en los `.rec` del humano. Por eso el aviso en la partida: dice si pasa.
- El tercer reporte de P11 (nick de una baja que no esta en la lista) no rompe aca: `analyse_round` lo toma con un autor o una victima ajenos.
- Ojo con `player_round_stats` (`stats.py`), que tambien usa el equipo 0 si nadie gano; `analyse_round` pisa su 1vX, asi que en la app manda `one_vx`.
- El caso sin ganador ya existe en la app (`my_team_won` nulo) y sale de los winrates. (arquitecto: del principal no sale; ver `## Diseno`.)

## Diseno

(arquitecto 20261224T0128Z-r6it39, sobre dev b17f188d) Se parte en dos. Este tramo se puede implementar ya y no choca con ninguna rama abierta. Filtros duros: pasa.
Probado en un spike con `.rec` sinteticos importados de punta a punta y la suite de Django en verde, `test_round_end.py` sin tocar.

**Por que en dos.** La ficha decia que una ronda sin ganador «sale de los winrates», y no es asi en el principal: `derive` (`aggregates.py:312`) divide `rounds_won` por **todas** las
rondas, y `RoundPlayer.won` guarda `False` si no hay ganador. `metricas.md` lo dice en «Por mapa y sitio» («baja el winrate») y en «Teamkills» («cuenta como no ganada»), y
`test_mapa_y_sitio.py` lo afirma. Hoy no se nota porque toda ronda importada sale con ganador. Dejarlas sin ganador ahora las contaria todas como no ganadas: si
pasa en 3 de 5 rondas, como en los reportes, el winrate se iria al suelo. Sacarlas del denominador cambia la definicion de una metrica que ya se muestra: es P10 y la
pregunta esta en `## Para el humano`.

**Tramo 1 (esta ficha):** el feed desempata cuando alcanza, y la partida avisa en que rondas el marcador no dijo nada. Lo que el feed tampoco resuelve queda con el ganador de
hoy, avisado. **Tramo 2 (idea P14 de `ALCANCE.md`, espera la respuesta):** esas rondas sin ganador, `one_vx` en cero sin ganador y el denominador.

**`backend/pydissect/events.py`:**
- `ganador_por_marcador(teams) -> int | None`: el unico indice con `score > startingScore`; `None` si no sube ninguno o suben los dos.
- `ganador_por_eliminacion(r, planter) -> int | None`: solo en `BOMB`. Victimas **distintas** (`target` de `KILL`, `username` de `DEATH`; el contador `deaths` suma repetidas).
  Un equipo cayo si tiene jugadores y estan todos. Con exactamente uno caido gana el otro; con los dos o ninguno, `None`. Excepcion: si el caido no es la defensa y hubo
  plant (`r.planted` o `planter > -1`), `None`: la bomba puede haber explotado con los atacantes muertos.
- `round_end`, desde Y9S4: se saca el bloque que asigna `won` antes del recorrido (el recorrido solo lee `won` antes de Y9S4) y el ganador se decide despues: marcador (`"score"`),
  si no eliminacion (`"feed"`), si no la regla de hoy, `0 if startingScore < score del equipo 0 else 1` (`"unknown"`). Va en `r.header["winnerSource"]` y se marca `won` a uno solo. La
  condicion de victoria se calcula como hoy sobre ese ganador. Antes de Y9S4 no cambia nada y la clave no existe.

**`backend/pydissect/match.py`, `round_to_dict`:** `"winnerSource": h.get("winnerSource", "")`. No va a la base ni a la API.

**`backend/replays/ingest.py`:** `avisos_de_ganador(rounds) -> list[str]`, sumado a `warnings` en `_import`; hasta dos lineas, con las rondas como en las pestañas (`R{roundNumber + 1}`),
unidas con comas e «y»:
- feed: «En R3 y R4 el marcador del replay no dice quién ganó: se tomó la eliminación que muestra el feed de bajas.»
- unknown: «En R5 el marcador del replay no dice quién ganó y el feed de bajas tampoco: su resultado puede estar mal.»
`MatchDetail.jsx` ya pinta `warnings` tal cual: sin frontend.

**Tests (skill de turno testing-with-discernment: una rama, un test; el parser con el lector falso, el aviso de punta a punta con `.rec`).** En `test_round_end.py`, sin tocar los que hay:
- `test_y9s4_marcador_mudo_y_un_equipo_muerto_gana_el_otro`: subTest con no sube ninguno y suben los dos, y con cada equipo caido (cuatro casos). **Dos fallan hoy**, los que
  la regla vieja le da al otro.
- `test_y9s4_marcador_mudo_y_los_dos_muertos_no_desempata`, `test_y9s4_marcador_mudo_una_victima_repetida_no_es_un_equipo_muerto` (cinco `KILL`, cuatro nicks).
- `test_y9s4_marcador_mudo_ataque_muerto_tras_un_plant_no_desempata`, y su pareja con la **defensa** muerta tras el plant, que si.
- `test_y9s4_marcador_mudo_fuera_de_bomba_no_usa_el_feed`.
- `test_y9s4_el_origen_del_ganador`: `score`, `feed` y `unknown`; y `test_previo_y9s4_no_anota_origen`.
- En todos: exactamente un equipo con `won`.
En `test_ingest.py`, con `build_rec` de `test_pydissect.py` y un feed armado a mano (patron `59 34 E5 8B 04`, 38 bytes, `00`, `22 D9 13 3C BA`, nick, 15 bytes, nick, 56 bytes, headshot;
los nicks van con su largo delante): `test_avisa_que_rondas_no_traen_ganador_legible` (una partida con las tres clases: `my_team_won`, los dos textos exactos y una `R` por ronda) y
`test_sin_rondas_mudas_no_hay_aviso`.

**`docs/formato-rec.md`**, en el parrafo «Desde Y9S4 el ganador...»: que pasa si el marcador no sube o sube para los dos, el desempate por eliminacion y su limite: en temporadas
nuevas el plant casi nunca se lee, asi que un ataque muerto despues de plantar puede salir como ganado por la defensa.

**Orden:** tests del parser en rojo -> `events.py` y `match.py` -> aviso y su test -> `formato-rec.md`.

**Puede romperse:** quien lea `teams[i]["won"]` dentro del recorrido de `round_end` desde Y9S4 (nadie). Un aviso viejo no aparece en lo ya importado: hay que releer los `.rec`.

**Verificacion manual (PC):** la de `## Verificar en el PC`. Lo que importa saber es **si sale algun aviso**: dice si el problema de los reportes pasa en tus replays, y cuanto pesa el tramo 2.

Skills: no aplica. Skills del repo: ninguna. Skill de turno: testing-with-discernment.
OMC: plan=APPROVE (receta 1 en pasada propia, sin subagentes: planner, architect y critic en este contexto). La antitesis, «dejar el ganador inventado sigue mintiendo», se
resolvio con el aviso y el tramo 2; la opcion de dejarlas sin ganador ya se descarto por lo de `derive` · revisión=— · verificación=—

## Implementacion

(dev 20261224T0137Z-r6it41, sobre dev e5d8a1bd, codigo en c8c66558) El tramo 1 completo, como el diseno: `ganador_por_marcador`, `ganador_por_eliminacion` y
`winnerSource` en el parser, `avisos_de_ganador` en `ingest.py` y el parrafo de `formato-rec.md`. Sin migracion, sin frontend y sin numeros nuevos en la UI.

Visto en rojo antes del arreglo (`manage.py test tests.test_round_end tests.test_ingest`: 3 fallas, 9 errores). Fallaban por el ganador los dos casos de la regla vieja (0-0
con el equipo 1 muerto y 1-1 con el 0 muerto) y la partida importada con `.rec`. Los tests de antes no se tocaron.

- **Un test mas que el diseno:** plant leido sin autor atribuible (`r.planted` sin `DEFUSER_PLANT_COMPLETE`): tampoco desempata.
- **Cruce contra el codigo de dev** (skill validate-data: el mismo numero por dos caminos): 20.000 rondas al azar por los dos `round_end`. Las previas a Y9S4 (6.779), las de un solo
  marcador que sube (5.800) y las `unknown` (4.853) salen iguales. De las 2.568 del feed cambian 1.280, justo las que la regla vieja le daba al equipo muerto. Desde Y9S4, siempre un
  solo ganador.
- **Mutaciones:** seis condiciones cambiadas una por una en `events.py` (un solo marcador, un solo caido, bomba, defensa, plant con y sin autor); cada una tira un test.

**Lo que no hace:** una ronda que nadie resuelve conserva el ganador supuesto (tramo 2, idea P14, espera al humano). Lo ya importado no cambia ni avisa hasta releer los `.rec` con
`import_replays --force`.

Skills: no aplica (el diseno ya resolvio el dominio).
Skills del repo: systematic-debugging (causa: `round_end` solo miraba el equipo 0), test-driven-development, verification-before-completion. De turno, validate-data (skillsf99);
data-visualization saltada: no hay graficos en el cambio.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre 8a707d07 (revisor 20261224T0129Z-r6it40), con dev cf3ce3e8 adentro (la 161). A ciegas primero, despues la ficha. Sin CRITICAL ni HIGH.

- [bug] [MEDIUM] `backend/pydissect/events.py`, `round_end`, rama Y9S4+
  Que pasa: con el marcador mudo, una desactivacion leida en el feed no desempata, aunque prueba que gano la defensa.
  Como reproducirlo: defensa en el equipo 0, marcador 0-0 sin subir, plant de `B0`, los cinco `B` muertos y `DEFUSER_DISABLE_COMPLETE` de `A0`: sale
  `unknown` y gana el equipo 1, con `DefusedBomb`. Antes de Y9S4 esa misma desactivacion decide.
  Arreglo sugerido: mirar la desactivacion antes que la eliminacion.
  No frena: en dev sale el mismo ganador, la partida ahora avisa que puede estar mal y los criterios solo piden la eliminacion. Va a `ALCANCE.md` (P15).

**Que se probo:**
- Oraculo aparte (vivos y muertos por nick): 60.000 rondas al azar con equipos de 1 a 5, victimas ajenas, abandonos y plants, 0 diferencias en ganador y origen
  (30.159 por marcador, 7.126 por feed, 22.715 supuestas).
- Cinco mutaciones mias mas. Dos sobrevivian: ignorar los `Death` sin autor y dar por muerto a un equipo sin jugadores. Sumo
  `test_y9s4_marcador_mudo_cuenta_tambien_las_muertes_sin_autor` y `test_y9s4_marcador_mudo_un_equipo_sin_jugadores_no_esta_muerto`, vistas en rojo con
  cada mutacion. No poner `won` en falso en el perdedor no cambia nada: ya nace en falso.
- Quitar la asignacion previa de `won` no afecta a nadie: el recorrido no la lee. La etiqueta `R{roundNumber + 1}` es la de las pestañas.
- Los criterios del tramo 1, cubiertos; el diff no sale de `archivos:`; `pydissect/` sigue sin Django.
- `verificar.sh`: VERDE 8a707d072 (1724 tests backend, 640 vitest, 211 e2e). Despues solo cambio esta ficha.

Para el Release: la pregunta de `## Para el humano` es del tramo 2 (P14) y la respuesta que hay en `ESTADO.md` es del coordinador, no de Benjamin.

Veredicto: aprobar.

Skills: testing-with-discernment (de turno, skillsf99). Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo MEDIUM (0 arreglados; pasada propia en los ejes de estandares, intencion y seguridad, sin subagente) · verificación=—

## QA

2026-12-24 sobre 6b745a26 (qa 20261224T0210Z-r6it43). Veredicto: aprobado.

120 partidas al azar, 911 archivos `.rec` sinteticos de verdad (cabecera, zstd y paquetes de bajas), importadas con `manage.py import_replays` en esta rama y en dev.
Equipos de 5, 3 y 1; Y9S3, Y9S4 y Y11S3; bomba y zona; con teamkills, muertes sin autor, victimas repetidas y nicks ajenos. El ganador y los avisos se
comparan con una cuenta aparte, hecha al generar.

| criterio | evidencia |
|---|---|
| sube un solo marcador | 369 rondas, identicas a dev |
| desempata el feed | 51 rondas: 28 cambian de ganador, 23 ya coincidian; todas como la cuenta aparte |
| nadie lo dice | 307 rondas con el ganador de dev, y todas avisadas |
| antes de Y9S4 | 184 rondas, identicas a dev |
| avisos | texto exacto en las 120 partidas (94 con aviso); las 24 partidas que cambian lo llevan |

- 0 diferencias. El resultado de la **partida** no cambia en ninguna, y el `won` de cada jugador propio sigue al de la ronda.
- Lo ya importado (base hecha con dev): `import_replays` a secas importa 0 y no cambia nada; `recompute` tampoco cambia ganadores; con `--force` queda igual a la base de esta
  rama y la partida excluida sigue excluida. De turno, content-hash-cache-pattern (skillsf99): la clave para no releer es `match_id` y el conteo de rondas,
  sin la version del parser, que sigue en 0.1.0; la app no sabe que partidas quedaron leidas con la regla vieja. Va a `ALCANCE.md` (G13).
- Aviso mas largo (R1, R2, R3, R4, R9, R10 y R11) en Chromium a 320 y 1280 px: entra, sin correr la pagina, consola limpia.
- API: partida que no existe 404; `until=foo`, `page=-1`, `map=` vacio, overview, trends, rounds y coach 200; sin trazas.
- Mutaciones: etiqueta corrida en uno, aviso sin sumar, `winnerSource` vacio y ganador invertido; cada una tira al menos una prueba.
- Limite: ningun `.rec` real, y ningun plant leido en estas partidas (lo cubren las pruebas de `test_round_end.py`).

Skills del repo: verification-before-completion. validate-data no aplica: ningun numero nuevo en la UI.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Verificar en el PC

`manage.py backup`, `python manage.py import_replays --force` y mirar en el detalle si alguna partida avisa «el marcador del replay no dice quién ganó». Solo pueden
cambiar de ganador las rondas con aviso. Si no sale ninguno, el problema no pasa en tus replays.

## Pendiente

## Para el humano

- (arquitecto 20261224T0128Z-r6it39, P10, no frena este tramo) Si una ronda no tiene ganador legible, ¿sale del winrate de rondas (ganadas / rondas **con ganador**) o cuenta como no ganada, que es lo que hoy dice
  `metricas.md`? Propuesta: que salga, como decidiste con las partidas que el marcador no cierra (fichas 50 y 68). Ningun numero de hoy cambia: toda ronda importada tiene ganador. Con el si, se hace la idea P14.
