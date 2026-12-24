# 182. Una copia de un `.rec` no tumba la partida

estado: disenado
candado: -
rama: -
tipo: bug
epica: -
area: parser
prioridad: 2
fuente: ALCANCE.md T49 (arquitecto 20261224T0212Z-r6it44); repetido por el PO sobre dev 37eecd0b
archivos: backend/pydissect/match.py, backend/replays/ingest.py, backend/replays/management/commands/export_round.py, backend/tests/test_pydissect.py, backend/tests/test_ingest.py, backend/tests/test_ajustes.py, docs/formato-rec.md
turnos: po 20261224T0150Z-r6it42, arquitecto 20261224T0233Z-r6it46

## PR

## Que gana quien usa la app

Si en la carpeta de una partida quedo una copia de un `.rec` («...R02 - copia.rec»), la partida entra igual y avisa que archivo ignoro. Hoy no entra ninguna ronda, y el registro dice
`IntegrityError: UNIQUE constraint failed`, que no le sirve a nadie para arreglarlo.

## Criterios de aceptacion

- [ ] Dos archivos de la misma ronda de la misma partida: entra la partida con cada ronda una vez, y `Match.warnings` nombra el archivo ignorado. Test que falla hoy.
- [ ] Cual queda no depende del orden en que el sistema lista la carpeta: siempre el mismo, con la regla escrita. Test con los dos ordenes.
- [ ] Ninguna cuenta sale doble: `rounds_count`, el marcador y tus rondas son los de la carpeta sin la copia. Test que compara las dos importaciones.
- [ ] La carpeta con la copia no se vuelve a leer en cada importacion ni en cada pasada del vigilante. Test.
- [ ] Un `.rec` de **otra** partida en la carpeta (otro `matchID`) no se toma por copia aunque tenga el mismo numero de ronda: se ignora y el aviso lo dice distinto. Test.

## Fuera de alcance

- Borrar o mover archivos del usuario: la app no toca la carpeta de replays.
- Elegir a mano cual de las dos usar.

## Notas del PO

- Repro: `import_match_folder` con el lector reemplazado por tres rondas numeradas 0, 1 y 1: `IntegrityError: UNIQUE constraint failed: replays_round.match_id, replays_round.number`, 0 partidas.
- Implementar despues de #178: comparten `pydissect/match.py`, `ingest.py` y la forma de avisar un archivo que no entro. La 178 ya guarda una firma de la carpeta para no releerla; con la copia
  adentro tiene que valer lo mismo.
- (Resuelto en `## Diseno`: queda.) El ultimo criterio esta sin comprobar en dev: no se sabe que hace hoy `_import` con dos `matchID` en una carpeta (toma el de la primera ronda). Que el Arquitecto lo mire antes de disenar; si
  no hace falta, se saca.

## Diseno

(arquitecto 20261224T0233Z-r6it46, sobre las ramas de la 175 y la 176 juntas) Implementar despues de #178: usa su `unreadable`, sus `round_paths` y su firma de carpeta. Filtros duros: pasa (sin red,
dependencias, POST ni migracion). La seleccion corrio en un spike con `.rec` sinteticos de verdad, y la suite de las dos ramas (1757 tests) paso entera encima. La 178 todavia no
tiene codigo: lo que se apoya en ella es de papel.

**El ultimo criterio queda, y es peor de lo que se temia.** Hoy, con tres rondas buenas y un `.rec` de otra partida en la carpeta: con el mismo numero de ronda, `IntegrityError`; con otro numero **entra
callado**. Si ordena antes, la partida queda guardada con el `matchID` ajeno (y puede pisar a esa otra partida); si ordena despues, el marcador final es el ajeno: una ganada 3-0 quedo 0-4.

**1. `pydissect/match.py`: `separar_sobrantes(carpeta, leidas) -> (quedan, ignoradas)`.** Funcion pura sobre `[(Path, Reader)]`; `MatchReader.read()` la llama con lo que se pudo leer (lo ilegible
ya salio en la 178), y de ella salen `self.rounds`, `self.round_paths` y `self.ignored`. `to_dict` suma la clave `ignored`: `[{"file", "round", "kept"}]`, con el `roundNumber` en `round`; `kept` en `None` dice que es de otra partida.
- *De que partida es la carpeta.* `propios` = archivos cuyo nombre empieza con `<carpeta>-R` (sin mirar mayusculas); si no hay ninguno (carpeta renombrada), todos. La partida es el `matchID` no vacio
  mas repetido entre los propios; en un empate, el primero por nombre.
- *Archivo ajeno* = trae un `matchID` no vacio y distinto **y no es propio**. Las dos cosas: Siege nombra el archivo con el de su carpeta, asi que una partida normal no puede perder una ronda por esta regla,
  aunque alguna vez trajera dos `matchID`.
- *Cual de las repetidas queda* (mismo `roundNumber`), en este orden: el que se llama `<carpeta>-R<digitos>.rec`; el de mas bytes, porque una copia cortada pierde; el nombre mas corto; el nombre. No
  depende del orden de la carpeta: probado con el orden de los archivos permutado.
- `quedan` va ordenado por `roundNumber`. El importador saca la hora de la primera y el marcador de la ultima, y «Copia de ...-R04.rec» sola ordena primera por nombre. El numero ya es unico en la
  partida (`unique_together`), prorroga incluida.

**2. `ingest.py`, `_import`** (con los pasos de la 178). `ignoradas = data.get("ignored", [])`, del dict y no del lector, como alli.
- El paso 3 (no rehacer si falta una ronda guardada) y el 4 («ya estaba importada») valen con ilegibles **o** ignoradas. Asi una copia sumada a una partida ya importada la rehace una vez, deja el aviso y
  guarda la firma. En el paso 3, un numero de ronda guardado que hoy trae solo un archivo ajeno no cuenta como perdido: para eso `ignored` trae su `round`. Si no es por un ilegible, el
  mensaje no dice «no se puede leer» sino «R1 ya estaba guardada y su archivo no está en la carpeta: la partida queda como estaba».
- `avisos_de_archivos(ignoradas)`, junto a `avisos_de_ganador`, detras del aviso de ilegibles. La etiqueta es `R{round + 1}`, como alli:
  - repetida: «Hay más de un archivo de R2: se usó <kept> y se ignoró <file>.» («se ignoraron <a> y <b>» si son varias). No dice «copia»: solo se sabe que el numero se repite.
  - ajena: «<file> es de otra partida: no se usó.» («<a> y <b> son de otra partida: no se usaron.»)
- Un ilegible que tiene copia sana: el aviso de la 178 dice que esa ronda no esta, y seria falso. Si el nombre sin `.rec` de un archivo que quedo contiene el del ilegible seguido de algo que no es un
  digito (o de nada), dice «No se pudo leer <a>: se usó <b> en su lugar.»
- `rounds_count` es `len(rounds)`, ya sin las ignoradas: marcador y cuentas salen solos.

**3. No releer.** Nada nuevo: con una copia hay mas archivos que `rounds_count`, y la firma de la 178 (cantidad, bytes, fecha, version) dice que ya se vio. Vale para el boton, el vigilante, `watch_replays` y
`import/status`. Al borrar la copia, la cuenta vuelve a cerrar y no se relee: el aviso queda hasta un `--force`. Se acepta.

**4.** `export_round` nombra las ignoradas por stderr, igual que los ilegibles. `docs/formato-rec.md`, «Donde estan los replays»: la regla de arriba en dos frases. Sin fila en `metricas.md`: ningun numero
cambia de definicion. El detalle ya muestra `warnings`: el frontend no se toca.

**Descartado:** decidir por el nombre del archivo sin leerlo (un renombrado engaña, y el numero de la cabecera manda), comparar el contenido (leer 50 a 80 MB dos veces para algo que el numero ya dice) y rechazar la carpeta
con un mensaje mejor (la persona igual se queda sin partida).

**Tests** (skill testing-strategy: la regla en el parser, el recorrido en la importacion; `.rec` de `build_rec`, sin mocks del lector; (R) = rojo sin el arreglo):
- `test_pydissect.py`, clase `SobrantesTests`: `test_la_copia_se_ignora_y_queda_el_original` (R; `subTest` con « - copia», «Copia de », « (1)» y un nombre cualquiera);
  `test_no_depende_del_orden_de_la_carpeta` (R; `list_replay_files` permutado); `test_sin_original_queda_la_mas_completa` (R); `test_un_archivo_de_otra_partida_se_ignora` (R; antes y despues en el orden, con
  numero repetido y libre); `test_un_archivo_propio_con_otro_id_no_se_pierde`; `test_en_una_carpeta_renombrada_manda_la_mayoria`; `test_sin_match_id_no_se_ignora_nada`.
- `test_ingest.py`, clase `ArchivosDeMasTests`: `test_con_la_copia_queda_igual_que_sin_ella` (R; compara `match_id`, `rounds_count`, marcador, resultado, rondas y tus filas de las dos importaciones, con la copia de una
  ronda del medio y de la ultima); `test_el_aviso_nombra_el_archivo` (R; copia y ajeno, textos exactos); `test_la_carpeta_con_la_copia_no_se_relee` (segundo `scan_and_import` da `[]`, sin `ImportLog`
  nuevo, `import/status` sin pendientes); `test_una_copia_sumada_a_una_partida_importada` (R; mismo `pk`, sigue excluida, una sola relectura);
  `test_la_copia_reemplaza_al_original_ilegible` (R); `test_la_partida_ajena_ya_importada_no_se_toca` (R).
- `test_ajustes.py`, `VigilanteTests`: `test_con_una_copia_revisa_una_sola_vez`, vaciando `_intentadas` entre medio.

**Orden:** tests del parser en rojo -> `match.py` -> tests de importacion -> `ingest.py` -> `export_round` -> `formato-rec.md`.

**Puede romperse:** los tests que reemplazan `MatchReader` por un `Mock` (por eso `ignored` se lee del dict), y quien use `reader.paths` a la par de `reader.rounds`: desde la 178 es `round_paths`.

**Limites que se aceptan:** si el original perdio telemetria y la copia esta entera, gana el original, porque es el que escribio Siege. Una partida vieja que ya entro mezclada con un archivo ajeno no se corrige sola: pide `--force`.

**Tamano:** unas 60 lineas de codigo y 200 de tests. Cabe en un turno.

Skills: no aplica. Skills del repo: testing-strategy (arriba).
OMC: plan=APPROVE (pasada propia, sin subagentes, 2 vueltas: la primera ignoraba todo `matchID` distinto, aun en un archivo propio, y elegia la copia en una carpeta renombrada) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Verificar en el PC

Copiar un `.rec` dentro de una carpeta de prueba (no la original) e importarla: la partida entra completa y su aviso nombra la copia.

## Para el humano

(nada)
