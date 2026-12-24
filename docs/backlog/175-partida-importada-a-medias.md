# 175. Una partida importada a medias se completa cuando llegan sus otras rondas

estado: entregado
candado: -
rama: claude/equipo-dev/175-partida-importada-a-medias
tipo: bug
epica: -
area: fullstack
prioridad: 1
fuente: repro del PO sobre dev b17f188d; `pending_folders` en `backend/replays/ingest.py`
archivos: backend/replays/ingest.py, backend/replays/views.py, backend/replays/management/commands/watch_replays.py, backend/tests/test_ingest.py, backend/tests/test_ajustes.py, frontend/src/components/RondasQueFaltan.jsx, frontend/e2e/rondas-que-faltan.spec.js
turnos: po 20261224T0123Z-r6it38, arquitecto 20261224T0128Z-r6it39, dev 20261224T0222Z-r6it45, revisor 20261224T0233Z-r6it46, qa 20261224T0259Z-r6it49, release 20261224T0259Z-r6it49

## PR

`[equipo-dev][fullstack] Una partida importada a medias se completa sola`. Sin migracion, `recompute` ni dependencias. Como probarlo, abajo en «Verificar en el PC».
La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

Si una partida entra cuando a su carpeta le faltan rondas, las que llegan despues se suman solas. Hoy quedan afuera para siempre, con el
marcador cortado, la app no lo dice y la app instalada no tiene ningun boton que lo arregle.

## Criterios de aceptacion

- [x] Con R1 y R2 importadas, llega la R3 a la carpeta: «Importar replays» la toma, y quedan 3 rondas, el marcador y el resultado de la R3, y una sola
      partida. Test que falla con el codigo de hoy.
- [x] La importacion automatica (`vigilante.revisar`) hace lo mismo en la pasada siguiente. Test.
- [x] Una carpeta importada que no cambio no se vuelve a leer: ni con el boton ni en cada pasada del vigilante. Test.
- [x] Si la carpeta tiene **menos** `.rec` que las rondas guardadas (Siege los rota), no se toca nada. Test.
- [x] Una partida excluida sigue excluida despues de completarse. Test.
- [x] `/api/import/status/` la cuenta como pendiente mientras le falten rondas por leer, y no como importada. Test.

## Fuera de alcance

- Releer una partida completa con un parser mas nuevo (idea G11).
- Que un `.rec` ilegible no tumbe la partida (idea T46).
- La lista de partidas con rondas que faltan (ficha 161) y su aviso en el detalle (idea G10).
- Cambiar los 60 s de espera (`IMPORT_QUIET_SECONDS`).

## Diseno

(arquitecto 20261224T0128Z-r6it39) El detalle, en `git log`. Una carpeta esta al dia si su nombre esta en `Match.folder` y tiene **a lo sumo** tantos `.rec` como
`rounds_count`; con mas, le faltan rondas por leer. `ingest.esta_al_dia` es esa regla, para el boton, el vigilante, `import/status` y `watch_replays`, que ademas guarda la
firma de lo que ya intento. `_import` ya sabia rehacer la partida conservando `pk` y `excluded`: no se toca.

Limites que se aceptan:
- Con la app abierta y mas de 60 s entre rondas, la partida se rehace en cada una.
- Un `.rec` ilegible de mas deja la partida pendiente y el boton lo reintenta con su error (178: tiene que contar tambien lo que no pudo leer).
- Si se borra una ronda ya importada y ademas llegan dos, la borrada se pierde de la base. Siege rota carpetas enteras.
- Rehacer cambia los `id` de ronda; nada los guarda.

Skills del repo: ninguna. Skill de turno: testing-with-discernment.
OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

(dev 20261224T0222Z-r6it45) La regla del diseno. Causa: `pending_folders` saltaba toda carpeta cuyo nombre ya estaba en `Match`, sin mirar cuantos `.rec` tenia. 7 tests en
rojo antes. Desvios: sin `order_by()` (Django 5 no lo mete en el GROUP BY) y tres tests de mas. El aviso dice «1 partida nueva» tambien cuando una se completa: no se toco.

Con una **copia** de una ronda en una carpeta ya importada, la partida pasa a pendiente y el boton da `IntegrityError` en cada clic; antes se saltaba callada. Lo guardado no
se toca. Lo cierra la 182, que tiene que contar los archivos que ignora.

Skills del repo: systematic-debugging, test-driven-development, ux-copy, verification-before-completion. Skill de turno: explore-data.
OMC: plan=— · revisión=0 CRITICAL/HIGH, 1 LOW (el aviso «partida nueva», sin arreglar) (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre 044b4e17 (revisor 20261224T0233Z-r6it46). Aprobar, sin CRITICAL ni HIGH. 300 casos al azar por el boton, el vigilante y `watch_replays` contra una cuenta aparte:
1529 lecturas, 0 diferencias. Con 1000 carpetas, `import/status` 84 ms. Dos MEDIUM que no frenan: un `.rec` que **crece** no cambia la cuenta (T51; en dev pasa igual) y la copia
de un `.rec` (182; conviene que no llegue mucho despues).

Skills del repo: verification-before-completion. De turno, ux-copy (skillsf99, reserva).
OMC: plan=— · revisión=2 hallazgos MEDIUM (0 arreglados; pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA

2026-12-24 sobre cff0781c, con dev 0d6f42f1 adentro (qa 20261224T0259Z-r6it49). Veredicto: aprobado. La app de verdad (`serve.py`) por HTTP y en Chromium, con `.rec` sinteticos.

| criterio | que se hizo | resultado |
|---|---|---|
| llega otra ronda, con el boton | 0 y 1 importadas; llegan 2 y 3; `POST /api/import/` | 4 rondas, 3-1, mismo `id`, una partida |
| el vigilante | base que dejo **dev** a medias; el hilo de `serve.py`, pasada de 2 s | las dos partidas completas solas |
| sin cambios no se relee | importar otra vez; seis segundos mas de vigilante | ni un `ImportLog` nuevo |
| menos `.rec` que rondas | se borran dos de cuatro e importar | 4 rondas siguen, 0 pendientes |
| excluida | excluida en dev, completada aca | sigue excluida |
| `import/status` | en cada paso | pendiente al llegar el archivo, tambien recien escrito; importada al completarse |

- **Los mismos numeros que importar de una vez:** 13 rutas de la API (69 KB) dan identico con la base completada de a poco y con una nueva. A mano: 4 + 3 ganadas de 10 rondas,
  70 %, y la API dice 70,0; marcador 4-2 y «victoria» en una, 3-1 e «incompleta» en la otra.
- Invariantes de la base al final de cada paso (skill de turno `data-modeling-discipline`): `rounds_count` igual a las rondas guardadas, `integrity_check` ok, `foreign_key_check` vacio. Las
  unicas de `match_id` y (`match`, `number`) ya estan en el esquema; `folder` no lo es, y por eso hace falta el `Max`.
- Un `.rec` de 1 byte sumado a una partida importada: un solo registro de error en tres pasadas y lo guardado intacto; al reemplazarlo por el bueno, se completa.
- `watch_replays --once` la completa, y repetido no relee. Mutacion: sacarle la espera de 60 s no tiraba ningun test; se agrego
  `test_watch_replays_espera_a_que_la_partida_termine`. Otras tres (`pending_folders` por nombre, `folders_imported` por nombre, `_import` que no rehace por una ronda) caen.
- Bordes: `?until=foo`, `?page=-1` en 200; `import/` sin JSON, 415; base vacia sin trazas.
- Accesibilidad de la nota que cambia: Critical 0, Major 0. Contraste 5,7:1, sin desborde a 320 px, el boton anda con Enter; consola limpia. Chunk inicial 207 KB: solo cambia una frase.

Hallazgos, ninguno frena:
- [LOW] Si Siege ya roto los otros `.rec` y vuelve solo el que faltaba, la carpeta tiene menos archivos que rondas y no pasa nada: el panel promete «se completa sola». Es el lado seguro
  (releerla perderia rondas) y el comando de antes tampoco lo hacia. Va a `ALCANCE.md` (G14).
- Tras importar estando en Datos, «Pendientes» y el panel siguen viejos hasta salir y volver. Ya pasaba en dev: idea G12.

`verificar.sh`: VERDE cff0781c2 (1744 tests backend, 644 vitest, 218 e2e).

Skills del repo: accessibility-review (arriba), validate-data (70 % recalculado; sin numero nuevo en la UI), verification-before-completion. Skill de turno: data-modeling-discipline.
OMC: plan=— · revisión=— · verificación=PASS (6 de 6 criterios; pasada propia, sin subagentes)

## Verificar en el PC

Con la importacion automatica apagada: sacar de una partida sin importar su ultimo `.rec`, importarla, devolver el archivo. Datos dice 1 pendiente, «Importar replays» la
completa y, al recargar la pagina, Pendientes vuelve a 0.

## Pendiente

## Para el humano

(nada)
