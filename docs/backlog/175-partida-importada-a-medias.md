# 175. Una partida importada a medias se completa cuando llegan sus otras rondas

estado: revisado
candado: qa 2026-12-24 03:07 UTC
rama: claude/equipo-dev/175-partida-importada-a-medias
tipo: bug
epica: -
area: fullstack
prioridad: 1
fuente: repro del PO sobre dev b17f188d; `pending_folders` en `backend/replays/ingest.py`
archivos: backend/replays/ingest.py, backend/replays/views.py, backend/replays/management/commands/watch_replays.py, backend/tests/test_ingest.py, backend/tests/test_ajustes.py, frontend/src/components/RondasQueFaltan.jsx, frontend/e2e/rondas-que-faltan.spec.js
turnos: po 20261224T0123Z-r6it38, arquitecto 20261224T0128Z-r6it39, dev 20261224T0222Z-r6it45, revisor 20261224T0233Z-r6it46, qa 20261224T0259Z-r6it49

## PR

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

## Notas del PO

- Reproducido con `.rec` sinteticos en dev b17f188d: importar R1 y R2, sumar la R3 y volver a importar da 0 carpetas con el vigilante y con el boton;
  `import/status` dice 1 de 1 importada y nada pendiente.
- La causa: `pending_folders` salta toda carpeta cuyo nombre ya esta en `Match`. `_import` si sabe completar (rehace la partida si la carpeta trae mas
  rondas que `rounds_count`): llamado a mano sobre esa carpeta, sin `force`, la deja en 3 rondas y conserva la exclusion.
- Cuando pasa: una pausa de mas de 60 s sin escribir `.rec` con la partida en juego, o una carpeta que se copia o sincroniza de a poco. No se pudo comprobar
  en la nube cada cuanto escribe Siege durante una ronda: **puede ser raro o pasar en cada partida**, y el arreglo es el mismo.
- La 161 (en cola) ya anoto que el boton no relee una carpeta importada, y su panel da un comando de consola para hacerlo. Si entra antes, este cambio
  corrige ese texto: con mas archivos en la carpeta ya no hace falta.
- `_ya_intentada` del vigilante compara cantidad y fecha de los `.rec`: ya deja pasar una carpeta que cambio.
- No hay migracion ni `recompute`. Las partidas a medias que ya estan en la base se completan solas si sus `.rec` siguen en el disco.

## Diseno

(arquitecto 20261224T0128Z-r6it39, sobre dev b17f188d) Implementar despues de #161 y #167: comparten `views.py`, y el panel de la 161 trae un texto que esta
ficha deja viejo. Filtros duros: pasa (sin POST nuevo, migracion, `recompute`, red ni dependencias). Una forma obvia; probada en un spike con `.rec`
sinteticos de punta a punta (vigilante, boton y `import/status`) y la suite de Django en verde.

**Regla.** Una carpeta esta al dia si su nombre esta en `Match.folder` y tiene **a lo sumo** tantos `.rec` como rondas guardadas (`rounds_count`). Con mas, le faltan
rondas por leer. `rounds_count` es siempre la cantidad de archivos leidos: hoy, si uno falla, no entra ninguno. `_import` ya usa esta misma cuenta para rehacer la
partida y conserva `pk` y `excluded`: no se toca.

**`backend/replays/ingest.py`**, tres funciones junto a `folder_is_settled`:
- `rondas_en_disco(folder) -> int`: los `*.rec` que son archivo (`is_file()`, como `list_replay_files`; si no, una carpeta `x.rec` quedaria pendiente para siempre).
- `rondas_guardadas() -> dict[str, int]`: `Match.objects.order_by().values_list("folder").annotate(Max("rounds_count"))`, una consulta. `order_by()` porque el orden del
  modelo entra al GROUP BY; `Max` porque dos partidas pueden venir de carpetas con el mismo nombre.
- `esta_al_dia(folder, guardadas) -> bool`: la regla.
- `pending_folders`: `known` pasa a `guardadas = rondas_guardadas()` y el salto a `if not force and esta_al_dia(folder, guardadas)`. Lo demas igual: `skip` y los 60 s van despues.

**`backend/replays/views.py`, `import_status`:** `guardadas` una vez y `al_dia = {f.name for f in folders if esta_al_dia(f, guardadas)}`; `folders_imported` y `pending` salen de ahi. La
forma de la respuesta no cambia y `Datos.jsx` no se toca.

**`backend/replays/management/commands/watch_replays.py`** (no estaba en la ficha): tiene su propio `known` por nombre y el mismo bug. Usa `rondas_guardadas()` y `esta_al_dia`.
Ademas guarda la firma de lo que ya intento (`vigilante._firma`, un dict local): sin eso, un `.rec` ilegible sumado a una partida importada se reintenta en cada
vuelta, con un `ImportLog` cada vez.

**`frontend/src/components/RondasQueFaltan.jsx`** (161): la nota del final, con el comando de consola, pasa a: «Si el archivo aparece, ponlo en su carpeta y dale a
«Importar replays»: la partida se completa sola.» Ningun test de la 161 mira el texto viejo; el e2e de abajo mira el nuevo.

**Tests (skill de turno testing-with-discernment: cada uno falla si se saca lo que prueba; nada de mocks del importador, `.rec` de verdad).** Los `.rec` salen de `build_rec` de
`test_pydissect.py` con `roundnumber`, `startingteamscore0/1` y `teamscore0/1`; la fecha del archivo con `os.utime` a una hora atras. `test_ingest.py`, clase `PartidaAMediasTests`:
- `test_la_ronda_que_llega_tarde_se_suma`: R1 y R2, despues R3; una partida, el mismo `pk`, 3 rondas, marcador y resultado de la R3. **Rojo con el codigo de hoy.**
- `test_una_carpeta_sin_cambios_no_se_vuelve_a_leer`: el segundo `scan_and_import` da `[]` y no suma `ImportLog`.
- `test_con_menos_rec_que_rondas_no_se_toca_nada`: se borra uno; 3 rondas siguen.
- `test_una_excluida_sigue_excluida_al_completarse`.
- `test_un_rec_nuevo_ilegible_no_borra_lo_guardado`: uno de 0 bytes; resultado con error, y las rondas de antes intactas.
- `test_con_la_partida_en_juego_no_entra`: el nuevo recien escrito, `quiet_seconds=60`; no se toma.
- `test_status_la_cuenta_como_pendiente_hasta_completarla`: `pending` y `folders_imported` antes y despues.
- `test_watch_replays_tambien_la_completa`: `call_command("watch_replays", "--once")`.
En `test_ajustes.py`, `VigilanteTests`: `test_completa_una_partida_a_medias_una_sola_vez` (`revisar()` da 1 y despues 0). En `rondas-que-faltan.spec.js`, una linea: el panel
con filas dice «se completa sola» y no nombra `manage.py`.

**Orden:** tests en rojo -> `ingest.py` -> `views.py` -> `watch_replays.py` -> la nota y su e2e.

**Puede romperse / limites que se aceptan:**
- `test_import_job.py::test_una_ya_importada_no_esta_pendiente` sigue valiendo (1 archivo, 6 rondas guardadas).
- Con la app abierta y mas de 60 s entre rondas, la partida se rehace en cada una: 1, 2, 3... archivos leidos. Es el precio de verla al dia; no se cambia la espera.
- Una partida con un `.rec` ilegible de mas queda pendiente y el boton lo reintenta con su error, igual que hoy una carpeta corrupta. Lo cierra la idea T46, que
  **tiene que** contar tambien los archivos que no pudo leer, o la carpeta quedaria pendiente siempre.
- Si de una partida importada se borra una ronda y ademas llegan dos nuevas, la cuenta sube y la borrada se pierde de la base. Siege rota carpetas enteras: no se cubre.
- Rehacer cambia los `id` de ronda; nada guarda esos `id` (los enlaces van por partida y numero).

**Verificacion manual (PC):** importar una partida, sacar antes su ultimo `.rec` y devolverlo: Datos dice 1 pendiente, «Importar replays» la completa y Pendientes vuelve a 0.

Skills: no aplica (mismo patron del repo).
Skills del repo: ninguna. Skill de turno: testing-with-discernment (que probar y a que nivel, arriba).
OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

(dev 20261224T0222Z-r6it45) La regla del diseno, en `ingest.esta_al_dia`: la usan el boton, el vigilante, `import/status` y `watch_replays`. `_import` no cambio.

**Causa.** `pending_folders` saltaba toda carpeta cuyo nombre ya estaba en `Match`, sin mirar cuantos `.rec` tenia; `watch_replays` repetia la misma cuenta.

**Rojo antes del arreglo** (`manage.py test tests.test_ingest tests.test_ajustes`, `FAILED (failures=7)`): llega tarde, excluida, `status`, los dos de `watch_replays`, `.rec`
ilegible y vigilante. Los demas son guardas, y pasaban antes. Con el arreglo puesto se rompio a mano cada pieza (`Max`, `is_file`, `<=` por `==` y por `<`, la firma de
`watch_replays`): cada una tira al menos un test.

**Desvios del diseno:**
- Sin `order_by()` en `rondas_guardadas`: Django 5 ya no mete el orden del modelo en el GROUP BY (mirado en el SQL), y ningun test caia al sacarlo.
- Tres tests de mas: una carpeta llamada `x.rec`, dos partidas con el mismo nombre de carpeta y el reintento de `watch_replays`. A los de `watch_replays` se les tapa
  `signal.signal`, o el comando se queda con el Ctrl+C de la suite.

**Lo que mostro el perfil de la base** (skill de turno `explore-data`; 5 partidas sinteticas, 14 rondas y despues 15): al completarse no hay `match_id` ni rondas repetidas,
`rounds_count` es igual a las rondas en todas, y el unico `won` nulo desaparece. Dos limites:
- Con una **copia** de una ronda (`... - copia.rec`) en una carpeta ya importada, la partida pasa a pendiente y «Importar replays» da `IntegrityError` en cada clic. Antes de
  este cambio esa carpeta se saltaba sin decir nada. Lo guardado no se toca. El arreglo es la idea T49 (ficha 182): al disenarla, contar los archivos que se ignoran, o
  quedaria pendiente siempre.
- Una carpeta entera copiada con otro nombre sigue pendiente siempre, igual que antes de este cambio.

El aviso dice «1 partida nueva» tambien cuando una se completa; no estaba en la ficha y no se toco. Sin probar con `.rec` de Siege: los de aca son sinteticos.

verificar.sh: VERDE 51d285a86 (1743 tests backend, 644 vitest, 213 e2e).

Skills: no aplica.
Skills del repo: systematic-debugging (causa y repro), test-driven-development (7 en rojo), ux-copy (la nota del panel), verification-before-completion (verificar.sh). modern-web-guidance: no aplica, solo cambia una frase. Skill de turno: explore-data.
OMC: plan=— · revisión=0 CRITICAL/HIGH, 1 LOW (el aviso «partida nueva», sin arreglar) (pasada propia, sin subagentes) · verificación=PASS (pasada propia)

## Revision

2026-12-24 sobre 044b4e17 (revisor 20261224T0233Z-r6it46), con dev 37eecd0b adentro. Aprobar: ningun CRITICAL ni HIGH. El diff se leyo con la ficha ya a la vista: no
fue a ciegas.

- 300 casos al azar de 12 pasos sobre tres carpetas con `.rec` sinteticos (llegan, se borran, llegan rotos, se sanan, recien escritos, exclusion que va y viene) por el
  boton, `vigilante.revisar` y `watch_replays --once`, contra una cuenta aparte: 1529 lecturas, 450 partidas completadas, 448 con error, **0 diferencias** en rondas, marcador, `pk`,
  exclusion, `import/status` y cantidad de lecturas. En 2 de las 450 se perdio una ronda ya borrada del disco: es el limite que acepta el diseno.
- Costo de contar los archivos de cada carpeta, con 1000 carpetas de 9 `.rec`: `import/status` 84 ms y una pasada del vigilante 66 ms (disco de la nube, no Windows).
- Mutaciones propias, cada una tira al menos una prueba: `import/status` por nombre, `Min` por `Max`, `excluded` pisado al rehacer y `watch_replays` por nombre.
- Los seis criterios, cubiertos por test. El diff no sale de `archivos:`; sin numero nuevo en la UI, asi que sin fila en `metricas.md`.
- Seguridad (lee nombres de archivo): sin rutas ni entrada nueva; solo cuenta dentro de `REPLAY_DIR`. Nada que anotar.

Hallazgos, ninguno frena:
- [bug] [MEDIUM] `ingest.py`, `esta_al_dia`: la cuenta no ve un archivo que **crece**. Si la ultima ronda entra cortada (60 s sin escribir) y el `.rec` se termina despues, el numero de
  archivos no cambia y queda cortada para siempre. Repro: R2 sin sus ultimos 10 bytes, importar (`ok`), completarla: el boton da `[]` y el vigilante 0. En dev pasa igual y la ficha
  pide rondas que llegan, no archivos que crecen. Va a `ALCANCE.md` (T51).
- [bug] [MEDIUM] La copia de un `.rec` en una carpeta importada da error en cada clic: ya esta dicho en Implementacion y es la 182. Conviene que no llegue mucho despues.
- `verificar.sh`: VERDE 044b4e177 (1743 tests backend, 644 vitest, 213 e2e). Despues solo cambio esta ficha.

Skills del repo: verification-before-completion. De turno, ux-copy (skillsf99, reserva): la nota del panel dice que hacer y que pasa, con el nombre exacto del boton; sin cambios.
OMC: plan=— · revisión=2 hallazgos MEDIUM (0 arreglados; pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA

## Verificar en el PC

Con la importacion automatica apagada: sacar de una partida sin importar su ultimo `.rec`, importarla, devolver el archivo. Datos dice 1 pendiente, «Importar replays» la
completa y Pendientes vuelve a 0.

## Pendiente

## Para el humano

(nada)
