# 178. Un `.rec` ilegible no tumba la partida entera

estado: disenado
candado: -
rama: -
tipo: bug
epica: -
area: parser
prioridad: 1
fuente: ALCANCE.md T46 y T47; repro del PO sobre dev cf3ce3e8
archivos: backend/pydissect/header.py, backend/pydissect/match.py, backend/replays/ingest.py, backend/replays/vigilante.py, backend/replays/models.py, backend/replays/migrations/0008_match_folder_signature.py, backend/replays/management/commands/export_round.py, backend/replays/management/commands/watch_replays.py, backend/tests/test_ingest.py, backend/tests/test_pydissect.py, backend/tests/test_ajustes.py, docs/formato-rec.md
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44

## PR

## Que gana quien usa la app

Si un archivo de la partida esta vacio o cortado, las otras rondas entran igual y la partida dice cual no se pudo leer. Hoy un solo `.rec` malo deja
afuera la partida entera, y el registro muestra un error que no nombra el archivo.

## Criterios de aceptacion

- [ ] Tres `.rec`, el del medio de 0 bytes: entran la primera y la tercera ronda, y `Match.warnings` nombra el archivo ilegible. Test que falla hoy.
- [ ] Lo mismo con el del medio cortado a mitad de la cabecera: hoy no da `InvalidFile` sino una ronda con los valores por defecto (numero 0), que choca
      con la primera. Se trata como ilegible. Test.
- [ ] Si ningun `.rec` de la carpeta se puede leer, no se crea la partida y el registro lo dice con el nombre del archivo. Test.
- [ ] Una carpeta con un archivo ilegible que no cambio no se vuelve a leer en cada importacion ni en cada pasada del vigilante. Test.
- [ ] Una ronda que entra sin telemetria (sin reloj y sin eventos) sigue entrando, pero la partida avisa que sus muertes no se leyeron. Test.

## Fuera de alcance

- Sacar de Sobrevives y del KST una ronda sin telemetria: cambia numeros que ya se muestran, y falta saber si pasa (queda en T47).
- Recuperar parte de un archivo cortado.
- Releer una partida desde la app (idea G11).

## Notas del PO

- Repro con `build_rec` de `tests/test_pydissect.py`, tres archivos por carpeta e `import_match_folder`:
  - el del medio vacio, o con 500 bytes de basura: `InvalidFile`, 0 partidas;
  - el del medio cortado en 200 bytes: `IntegrityError: UNIQUE constraint failed: replays_round.match_id, replays_round.number`, 0 partidas;
  - uno con la cabecera entera y sin telemetria: entra, y sus jugadores figuran vivos y con aporte (`survived` y `kst` en verdadero), sin aviso.
- `MatchReader.read` (`pydissect/match.py`) lee todos los archivos sin atrapar por archivo, y `to_dict` empareja rondas y rutas con `strict=True`: las dos
  listas tienen que saltarse el mismo.
- `pydissect/` no importa Django: que devuelva cuales no pudo leer, y que `ingest.py` arme el aviso, como `avisos_de_ganador` de la ficha 176.
- Implementar despues de #175 y #176. La 175 compara cuantos `.rec` hay en la carpeta con `rounds_count`: con una ronda ilegible esa cuenta nunca cierra, y sin
  cuidado la carpeta se releeria siempre. La ronda que no entro aparece sola en «Rondas que faltan» (ficha 161).

## Diseno

(arquitecto 20261224T0212Z-r6it44, sobre dev cf3ce3e8 con la rama de la 176 adentro) Implementar despues de #175 y #176: la 175 deja `rondas_guardadas` y `esta_al_dia`, que esta ficha cambia, y la
176, `avisos_de_ganador`. Filtros duros: pasa (sin red, dependencias ni POST nuevos; la migracion solo agrega una columna con valor por defecto). Todo lo de abajo corrio en un spike
con `.rec` sinteticos.

**1. Cabecera cortada = `InvalidFile`** (`read_header`). El bucle termina al leer `teamscore1`; si antes se acaba el archivo, hoy sale con lo que haya. Pasa a
`raise InvalidFile("la cabecera está cortada") from None`. Spike: un `.rec` cortado en cada uno de sus 1405 bytes de cabecera da siempre un error, y desde el frame zstd entra siempre.

**2. `MatchReader` salta el que no puede leer.** `read()` envuelve cada archivo:
- `OSError` y `MemoryError` se relanzan: un archivo tomado por otro programa se lee bien mas tarde, y darlo por ilegible lo dejaria afuera para siempre. La carpeta falla entera, como hoy.
- Cualquier otra `Exception` va a `self.unreadable`, `{"file", "error"}` con `f"{type(exc).__name__}: {exc}"`, y un `log.warning`. Amplio a proposito, con su comentario: bytes corruptos
  pueden dar un `ValueError` o un `IndexError`.
- Los leidos van a `self.rounds` y, a la par, a `self.round_paths`; `to_dict` empareja esas dos (`strict=True` queda) y suma la clave `unreadable`. `self.paths` sigue siendo todo lo que hay.
- `export_round` escribe los ilegibles por stderr y, si no quedo ninguna ronda, `CommandError`.

**3. `_import`** (`ingest.py`), en este orden. Lee `ilegibles = data.get("unreadable", [])` del dict y no del lector: varios tests reemplazan `MatchReader` por un `Mock`, y un atributo suyo
seria verdadero.
1. `firma = firma_de_carpeta(folder)` **antes** de leer: si un archivo cambia mientras se lee, la firma guardada no calza y se relee.
2. Sin rondas: no se crea la partida; el mensaje nombra los archivos y su error, hasta 3 y «y N más».
3. Con ilegibles y la partida ya guardada: si alguna ronda guardada (por `Round.number`, no por nombre de archivo) no esta entre las leidas, **no se rehace, tampoco con `force`**. Se guarda
   la firma (para no reintentar) y sale `ok=False`: «R1 ya estaba guardada y su archivo ahora no se puede leer: la partida queda como estaba». Sin esto, un archivo que se rompe despues de
   importado borraria su ronda en cuanto llegue otra.
4. «Ya estaba importada» solo sin ilegibles; con ilegibles se rehace, que es lo que pone el aviso. Conserva `pk` y `excluded`, como hoy.
5. El aviso, primero en `Match.warnings`: «No se pudo leer <archivo>: esa ronda no está en la partida.» o «No se pudieron leer <a> y <b>: esas rondas no están en la partida.» El tipo de
   error va solo al registro. El mensaje del registro pasa de `ok` a «ok, sin <archivo>: no se pudo leer».

**4. No releer lo que no cambio.** La cuenta de la 175 (`.rec` en disco <= `rounds_count`) nunca cierra con un ilegible. Columna nueva `Match.folder_signature` (`CharField(64)`, vacia por
defecto) y `firma_de_carpeta(folder) -> str` en `ingest.py`: `"<version del parser>:<cantidad>:<suma de bytes>:<mtime_ns mas nuevo>"`.
- `esta_al_dia` conserva su firma y su primera regla, y suma: o la firma de la carpeta es una de las guardadas para ese nombre. `rondas_guardadas()` pasa a devolver
  `dict[str, tuple[int, set[str]]]`. La firma se calcula solo si sobran archivos.
- La **suma de bytes** hace falta: una sincronizacion que completa un archivo vacio suele conservar su fecha, y con cantidad y fecha (`vigilante._firma` de hoy) no se notaria. Por eso
  `vigilante._firma` desaparece y el vigilante y `watch_replays` usan esta, la misma para los tres.
- La **version del parser** (`pydissect.__version__`) hace que una app que ya sepa leer ese archivo lo reintente una vez, sin tocar las partidas completas. Hoy es `0.1.0` y no se subio nunca:
  `docs/formato-rec.md` pasa a decir que se sube con cada arreglo de lectura. Esta ficha no la sube.
- Una partida vieja tiene la firma vacia y queda con la regla de la cuenta: no se relee nada al actualizar.

Descartado: contar los ilegibles en una columna (un archivo que se completa no cambia la cuenta y no se releeria); deducirlos de `warnings` (texto para personas); y el hash del contenido de la
skill de turno: el vigilante pasa cada 20 s y tendria que leer 50 a 80 MB por carpeta. Queda su idea, invalidar por lo que hay y no por la ruta, con un dato que da `stat`.

**5. Ronda sin telemetria.** `avisos_de_telemetria(rounds)`, junto a `avisos_de_ganador`: las que no tienen `clockStart` ni `matchFeedback`. «De R2 no se leyeron las muertes: sus
jugadores figuran vivos.» / «De R2 y R4 no se leyeron las muertes: sus jugadores figuran vivos.» La lista «R2, R3 y R5» de `avisos_de_ganador` se saca a una funcion que usan las dos. No
cambia ningun numero (eso es T47).

**`docs/formato-rec.md`**: en «La cabecera», que cortada es `InvalidFile`; y donde dice que la bomba deja «su carpeta como import fallido», que ahora se salta ese archivo.

**Tests.** Nada de mocks del lector: `.rec` de `build_rec` en una carpeta temporal, con `os.utime` a una hora atras. (R) = rojo con el codigo de antes.
- `test_pydissect.py`: `test_la_cabecera_cortada_en_cualquier_byte_es_un_error` (R); `test_match_reader_salta_el_ilegible_y_lo_nombra` (R), con la ruta de cada ronda en su `file`;
  `test_un_error_de_disco_no_es_un_archivo_ilegible` (`open` lanza `PermissionError`: sale de `read()`).
- `test_ingest.py`, clase `RecIlegibleTests`: `test_el_del_medio_ilegible_no_tumba_la_partida` (R; `subTest` con vacio, 500 bytes de basura, cortado en 200, y ese mismo relleno con ceros);
  `test_si_ninguno_se_lee_no_hay_partida_y_se_nombran`; `test_una_carpeta_con_un_ilegible_no_se_relee` (segundo `scan_and_import` da `[]`, sin `ImportLog` nuevo, y
  `import/status` no la cuenta pendiente); `test_si_el_ilegible_se_completa_con_la_misma_fecha_entra` (mismo `pk`, 3 rondas, sin aviso, sigue excluida);
  `test_una_ronda_guardada_que_se_rompe_no_se_pierde` (R1 se vacia y llega R3: siguen R1 y R2, tambien con `force`; al volver R1 entran las tres);
  `test_otra_version_del_parser_reintenta_el_ilegible`; `test_una_partida_sin_firma_no_se_relee`; `test_una_ronda_sin_telemetria_avisa`; `test_watch_replays_no_reintenta`.
- `test_ajustes.py`, `VigilanteTests`: `test_con_un_ilegible_revisa_una_sola_vez` (vaciando `_intentadas` entre medio, como si se reabriera la app).
- **Dos tests que ya existen cambian**, y no porque esten mal: `test_un_rec_nuevo_ilegible_no_borra_lo_guardado` (175) espera un error y ahora la partida queda `ok` con su aviso y las mismas
  rondas; y `AvisoDeGanadorTests` (176) compara la lista entera de avisos con rondas sin reloj: su `_importar` antepone un reloj al `payload`,
  `b"\x1f\x07\xef\xc9\x04" + (170).to_bytes(4, "little") + bytes(8)`. Sin eso caen dos; con eso, la suite de la 176 (1724 tests)
  paso entera sobre el spike.

**Orden:** tests en rojo -> `header.py` y `match.py` -> columna y migracion -> `ingest.py` -> vigilante y `watch_replays` -> `export_round` -> `formato-rec.md`.

**Pre-mortem (modo deliberado):**
- *Una temporada nueva rompe el parser en algunas rondas y entran partidas a medias.* Hoy no entraria ninguna; ahora entran, avisan, y la version del parser las reintenta.
- *Se pierde una ronda buena.* Solo se rehace si todo lo guardado se volvio a leer (3.3), y dentro de la transaccion que ya existe.
- *La carpeta se relee cada 20 s.* La firma se guarda en las dos salidas que tocan una partida (rehecha y conservada); si no hay partida, la frena `_intentadas`, como hoy.

**Limites que se aceptan:**
- Una telemetria cortada a la mitad trae reloj y algunos eventos: entra sin aviso. No hay con que distinguirla.
- Si la ilegible es la primera, la hora de la partida es la de la segunda ronda hasta que se complete.
- Dos archivos con el mismo numero de ronda (una copia «R02 - copia.rec») siguen tumbando la partida con `IntegrityError`.
- Rehacer una partida cambia los `id` de ronda, igual que en la 175.

**Verificacion manual (PC):** copiar una carpeta `Match-*` a una de prueba, vaciar una ronda del medio, importarla: entra el resto, el detalle nombra el archivo y Datos no la deja pendiente.
Devolver el archivo bueno e importar otra vez: se completa.

Skills: no aplica (el repo ya resuelve importacion y firma). Skills del repo: testing-strategy (la regla en el parser, el recorrido en la importacion). De turno: content-hash-cache-pattern
(skillsf99), usada para la firma del punto 4.
OMC: plan=APPROVE (pasada propia, sin subagentes, 2 vueltas: la primera dejaba perder una ronda guardada y no notaba un archivo completado con la misma fecha) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

- (po, no frena) Si algun aviso de esta ficha aparece en tus partidas, dilo: decide si T47 vale la pena.
