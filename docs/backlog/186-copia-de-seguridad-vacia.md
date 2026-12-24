# 186. La copia de seguridad nunca queda vacia ni borra las buenas

estado: disenado
candado: -
rama: -
tipo: bug
epica: -
area: backend
prioridad: 1
fuente: caza de bugs del PO sobre `replays/backup.py` en dev e233e4e6, con la skill cazar-bugs
archivos: backend/replays/backup.py, backend/replays/management/commands/backup.py, backend/tests/test_backup.py, backend/tests/test_ajustes.py, README.md
turnos: po 20261224T2223Z-r6v02, arquitecto 20261224T2227Z-r6v03

## PR

## Que gana quien usa la app

La copia es lo unico que salva el historial cuando el juego borra los replays viejos. Hoy, en dos casos, dice que esta hecha y no guarda nada; en uno de ellos, ademas, termina borrando las copias buenas.

## Criterios de aceptacion

- [ ] Con la base en una carpeta que tiene `#`, `?` o `%20` en el nombre, la copia trae las mismas tablas y filas que la base, y no aparece ningun archivo nuevo fuera de `backups/`. Test con los tres.
- [ ] Una copia que falla a la mitad no deja ningun archivo `db-*.sqlite3`. Test con una base danada.
- [ ] Despues de una que falla, `hace_falta_copia()` sigue diciendo lo mismo que antes. Test.
- [ ] Con `keep` copias buenas, fallar varias veces y despues acertar no borra ninguna buena de mas. Test.
- [ ] `manage.py backup` dice que fallo y por que. Test. (El mismo mensaje en el boton de Ajustes paso a la ficha 189.)
- [ ] Las copias vacias que ya haya en el disco no cuentan como la mas nueva ni ocupan un lugar en la rotacion, y no se borran solas. Test.

## Fuera de alcance

- El mensaje en el boton de Ajustes: ficha 189.
- Volver a una copia desde la app (idea G14).
- Que la copia no espere para siempre si otro programa tiene la base tomada (idea T53).

## Notas del PO

Reproducido en dev e233e4e6, con una base de 1,5 MB y 3000 filas:

- **Ruta con `#`** (`/tmp/.../Benja #1/db.sqlite3`): `backup_database` termina bien y devuelve una copia de 4096 bytes con 0 tablas. La ruta va sin escapar en `file:{origen}?mode=ro`: lo que sigue al `#`
  se corta, `mode=ro` tambien, y SQLite crea una base vacia llamada `Benja ` al lado de la carpeta. Con `?` pasa lo mismo. Con `%20` da `unable to open database file`. Con tildes y espacios anda bien.
- **Copia que falla** (`database disk image is malformed`): queda `db-<fecha>.sqlite3` de 0 bytes. `hace_falta_copia()` pasa de `True` a `False` con ese archivo, asi que la copia semanal no se
  reintenta en siete dias. Con `keep=3`, tres copias buenas, tres fallas y un acierto quedan `[1544192, 0, 0]`: las tres buenas se borraron.
- `make_backup` (`views.py`) solo atrapa `FileNotFoundError`: `sqlite3.Error` y `OSError` (disco lleno) salen como 500.
- En Windows, `#` y `%` son validos en el nombre de una carpeta; `?` no. `Path.as_uri()` escapa los tres, y hay que comprobarlo con una ruta con unidad.

## Diseno

(arquitecto 20261224T2227Z-r6v03, sobre dev e233e4e6) Filtros duros: pasa. Una forma obvia, probada entera en un spike descartado.

**Partida en dos.** El texto del boton cambia `make_backup` en `views.py`, que tienen abierto la 173, la 180 y la 181. Lo que pierde datos no toca ese archivo y no tiene por que esperarlas: va aca, y el
mensaje pasa a la ficha 189. Mientras tanto el boton sigue diciendo que fallo, sin el motivo, como hoy.

**`backend/replays/backup.py`**
- `class CopiaFallida(RuntimeError)`: el mensaje lo lee el usuario, con tildes. Empieza con «No se pudo hacer la copia: » y termina con «Las copias que ya tenías siguen ahí.».
- `_abrir_lectura(ruta)`: `sqlite3.connect(f"file:{quote(os.fsencode(ruta), safe='')}?mode=ro", uri=True)`. **No `Path.as_uri()`**, que era la idea de la nota: con la base en una carpeta de red
  (`\\nas\r6`, un `%APPDATA%` redirigido) da `file://nas/...` y SQLite responde `invalid uri authority: nas`; hoy la ruta va sin `//` y SQLite la toma literal
  (leido, no probado en Windows). Con `safe=''` SQLite recupera la ruta literal, relativa o absoluta.
  Comentar el porque en el codigo.
- `backup_database`: el `FileNotFoundError` de «no existe la base» queda igual y afuera del `try`. Despues, en este orden:
  1. crear la carpeta; copiar a `db-<uuid4().hex>.tmp` en la misma carpeta. No termina en `.sqlite3`, asi que `existing_backups` no lo ve; el uuid evita que dos copias a la vez escriban el mismo archivo;
  2. con las dos conexiones cerradas (Windows no deja renombrar un archivo abierto; `with sqlite3.connect()` no cierra: usar `contextlib.closing`), `_comprobar(temporal)`: `PRAGMA quick_check(1)` tiene que
     dar `ok` y tiene que haber al menos una tabla. Si no, `CopiaFallida` con «la base está dañada» o «la base está vacía»;
  3. `_nombre_libre(carpeta)`, `os.replace`, y recien ahi `_rotar`. En `finally`, borrar el temporal y su `-journal`.
  - `sqlite3.Error` y `OSError` de esos pasos se convierten en `CopiaFallida` con `from exc`. `_rotar` queda fuera del `try`: ahi la copia ya esta hecha.
- **Por que `quick_check`:** con un tramo danado en el medio del archivo, `Connection.backup` termina sin error y deja una copia danada; diez de esas y la rotacion se lleva las buenas. En el spike, 87 MB:
  0,11 s de copia y 0,05 s de comprobacion.
- `_motivo(exc)`: por `getattr(exc, "sqlite_errorcode", 0) & 0xFF` (3.11+; `backup()` lo trae). `SQLITE_CORRUPT` y `SQLITE_NOTADB`: «la base está dañada»; `SQLITE_FULL` y `errno.ENOSPC`: «no queda espacio en el
  disco»; cualquier otro, `str(exc)`.
- `_sirve(copia)`: abre con `_abrir_lectura` y dice si hay alguna tabla; `sqlite3.Error` es `False`. `existing_backups` filtra con ella. Con eso solo quedan arregladas `hace_falta_copia`, la rotacion, la lista de
  Ajustes y `--list`. Las vacias que ya hay son de 0 bytes (la falla) y de 4096 (el `#`): por eso se mira el contenido y no el tamano. Una que no se puede abrir en ese momento tampoco cuenta: a lo mas
  se hace una copia de mas, y nunca se borra algo que no se pudo mirar.
- `_rotar`: una copia que no se deja borrar (`OSError`, abierta en otro programa en Windows) se salta y no va en `removed`. Hoy eso haria fallar una copia que ya esta hecha.
- Temporales de una app cerrada a la mitad: tras una copia buena, borrar los `db-*.tmp` de esa carpeta con mas de un dia. Solo ese patron.

**`management/commands/backup.py`:** el `except` toma tambien `CopiaFallida`, con la misma salida por stderr.

**`serve.py`:** nada. `copia_semanal` ya atrapa todo y lo anota; como la falla no deja archivo, se reintenta al abrir de nuevo.

**Tests**, `test_backup.py`, cada uno en rojo antes:
- `test_una_carpeta_con_simbolos_copia_todo`: `subTest` con `Benja #1`, `que?` (saltar en Windows, `os.name == "nt"`) y `a%20b`; mismas tablas y filas, y la lista de archivos fuera de `backups/` igual antes y despues.
- `test_la_ruta_de_red_no_se_toma_por_un_servidor`: con `sqlite3.connect` reemplazado, la URI de `PureWindowsPath(r"\\nas\r6\db.sqlite3")` empieza con `file:%5C%5Cnas`.
- `test_una_base_cortada_no_deja_archivos`: la mitad de los bytes; `CopiaFallida` con «dañada» y la carpeta vacia, sin temporales.
- `test_un_tramo_danado_en_el_medio_tampoco_se_guarda`: `base_de_prueba` con 30000 filas (la de 3 no tiene tantas paginas), pisar las paginas 50 a 60 con `b"\xff"`. Es el que justifica `quick_check`.
- `test_una_base_sin_tablas_no_es_una_copia`: origen de 0 bytes.
- `test_fallar_no_cambia_si_hace_falta_copia`: con una de hace ocho dias, `True` antes y despues.
- `test_fallar_varias_veces_y_acertar_no_borra_las_buenas`: `keep=3`, tres buenas, tres fallas, un acierto: quedan la nueva y las dos buenas mas nuevas.
- `test_las_vacias_que_ya_habia_no_cuentan_ni_se_borran`: una de 0 bytes y una base sin tablas, con fecha futura; `existing_backups` no las trae, la rotacion respeta `keep` buenas y las dos siguen en disco.
- `test_una_copia_que_no_se_deja_borrar_no_es_una_falla`: `Path.unlink` con `PermissionError` solo para esa.
- `test_un_temporal_viejo_se_limpia_y_uno_de_ahora_no`.
- El comando: base danada, el motivo sale por stderr y no «Copia lista».

**`test_ajustes.py`:** `CopiaSemanalTests._copia` escribe `b"x"`, que deja de ser una copia: que cree un SQLite con una tabla. Es el dato de prueba, no lo que afirma: los `assert` no se tocan. En el spike, los
unicos rojos de los dos archivos fueron los dos tests que usan ese dato.

**README**, «Copias de seguridad»: una frase, la app comprueba cada copia y si falla no deja un archivo a medias ni borra las anteriores. **`docs/metricas.md`:** nada.

**Orden:** tests en rojo -> `_abrir_lectura` -> temporal, comprobar y mensaje -> `_sirve` -> rotacion -> comando.

**Puede romperse:**
- Quien tiene la base danada deja de recibir copias nuevas: es a proposito (conserva las buenas), y con la 189 el boton se lo dice.
- La lista de Ajustes puede mostrar menos copias que ayer: las que faltan estaban vacias y siguen en la carpeta.
- `existing_backups` abre cada copia (10 archivos, una consulta al esquema): sin costo visible.
- La base tomada por otro programa sigue esperando sin limite: es la T53.

**Verificacion manual:** `DATA_DIR` y `SQLITE_PATH` en una carpeta `prueba #1`, `seed_demo`, el boton de Ajustes: el tamano de la copia es el de la base y no aparece ningun archivo `prueba `. En el PC (Windows): lo
mismo con `C:\prueba #1`.

Skills: no aplica. Skills del repo: ninguna. OMC: plan=— (una forma obvia, no toca datos ya importados) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
