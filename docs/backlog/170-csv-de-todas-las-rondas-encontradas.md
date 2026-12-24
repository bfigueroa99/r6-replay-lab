# 170. El CSV de Rondas y Partidas trae todo lo encontrado, no solo la pagina

estado: aprobado
candado: qa 2026-12-24T00:52Z
rama: claude/equipo-dev/170-csv-de-todas-las-rondas-encontradas
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: QA de la 159 (20261223T2127Z-r6it22): con 146 rondas encontradas, «Descargar CSV» baja 50
archivos: frontend/src/traerTodo.js, frontend/src/traerTodo.test.js, frontend/src/components/ui.jsx, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/src/buscadorRondas.js, frontend/e2e/csv-completo.spec.js, docs/metricas.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29, dev 20261223T2332Z-r6it31, revisor 20261224T0004Z-r6it32, qa 20261224T0026Z-r6it35

## PR

## Que gana quien usa la app

El CSV de Rondas trae todas las que encontraste, no las 50 de la pagina a la vista. Hoy el archivo sale cortado sin decirlo: quien
lo suma en Excel saca un winrate de otra muestra que el que lee arriba.

## Criterios de aceptacion

- [x] En Rondas, con mas de 50 encontradas, el CSV trae tantas filas como dice la cuenta de arriba, en el mismo orden, con el tipo,
      el resultado y los filtros puestos. e2e con `seed_demo` sin tipo: 203 filas, contando la descarga.
- [x] Mismas columnas, mismo formato (punto y coma, coma decimal, tildes) y mismo escape de formulas que las otras tablas.
- [x] Una partida excluida no aparece. Con 50 o menos, el archivo es el de hoy.
- [x] Lo mismo en Partidas, que tambien pagina de a 50 con el mismo boton (`Matches.jsx`). Test con mas de 50 partidas.
- [x] Si la descarga falla o tarda, la pagina lo dice; no baja un archivo a medias.

## Fuera de alcance

- Columnas nuevas o los diez jugadores de cada ronda: eso es la ficha 149.
- Otro formato que no sea CSV.

## Notas del PO

- Verificado en dev 9594fa73: `DataTable` exporta las filas que recibe (`frontend/src/components/ui.jsx`), y `/api/rounds/` acota
  `limit` a 200, asi que pedir todo de una vez no alcanza con el tope de hoy.
- Dos caminos: juntar las paginas en el navegador o una tabla nueva en `export.py`. Lo decide el Arquitecto; la columna de la
  ronda es 1-based en la pantalla (R1) y 0-based en la API.

## Diseno

(arquitecto 20261223T2302Z-r6it29, sobre dev 4d4ed48d) Se puede tomar ya: con las ramas abiertas solo comparte `metricas.md`, en otra fila. Filtros duros: pasa; no
toca el backend.

**Decision: juntar las paginas en el navegador.** `export.py` es el camino de scripting (coma, punto decimal, sin BOM, claves en ingles), y su
encabezado explica por que no se unifica con el boton. Una tabla nueva ahi repetiria en Python las columnas, el formato y el escape que ya
hacen `csvText` y `textoParaPlanilla`. Subir el tope de 200 de `/api/rounds/` tampoco: `match_list` filtra con `match__in=page` y chocaria con el
tope de parametros de SQLite. Medido en `seed_demo`: 200 rondas en 6 ms, asi que un historial de 5 000 son 25 pedidos seguidos, menos de un segundo.

**Una premisa a precisar:** en **Rondas** una partida excluida no aparece (`find_rounds` sale de `base_queryset`). En **Partidas** la lista si la muestra,
con su chip, y su CSV de hoy la trae: sigue igual. El criterio 3 vale para Rondas.

**`frontend/src/traerTodo.js`**, sin React: `traerTodo(pedir, { lista, clave })`.
- `pedir(offset, limite)` devuelve la respuesta de la API. Pide de a 200, **una detras de otra**, hasta juntar `total` o recibir una pagina vacia.
- Al final exige que haya `total` filas con `clave(fila)` distinta y que `total` no haya cambiado entre pedidos. Si no, lanza «La lista cambió mientras se
  bajaba. Prueba de nuevo.»: con una importacion en curso las paginas se corren y el archivo saldria con filas repetidas o de menos. No reintenta solo.

**`components/ui.jsx`, `DataTable`**: prop opcional `csvTodas`, una funcion que promete **todas** las filas. Sin ella nada cambia.
- Con ella, el boton espera, ordena con el orden vigente de la tabla (`ordenarFilas(filas, sort)`) y llama a `descargarCsv`. En Partidas, si ordenaste por
  Rating, el archivo sale ordenado por Rating entero, no por paginas.
- Mientras baja: «Descargando…», `aria-disabled` y sin accion (no `disabled`, que suelta el foco: ficha 153). `title`: «Baja todas las filas
  encontradas, no solo esta página».
- Si falla: ningun archivo, y al lado del boton «No se pudo descargar: <motivo>», en un `<span role="status" className="note">` que existe siempre que haya
  `csvTodas` (una region que aparece con el texto adentro puede quedar en silencio, como dice `Aviso`). Se borra al volver a apretar.

**Paginas:** `csvTodas` solo si `total > PAGE`; con 50 o menos el camino es el de hoy.
- `Rondas.jsx`: `pedir` = `get('/rounds/', { ...filters, kind: tipo, result: resultado, limit, offset })`, `lista` `rounds`, `clave` partida y numero. **Al
  final pasa todo junto por `filasDeRondas`**, no pagina por pagina: `orden` arranca en 0 en cada llamada y mezclaria las paginas.
- `Matches.jsx`: `pedir` = `get('/matches/', paramsDePartidas(filters, resultado, offset, limite))`, `lista` `matches`, `clave` `id`.
- Los filtros son los del momento del clic. `docs/metricas.md`, fila **Buscador de rondas**: «Su CSV trae todas las encontradas, no solo la pagina a la vista.»

**Tests:**
- `traerTodo.test.js`: 450 filas dan tres pedidos (0, 200, 400) y salen en orden; 200 justas, un pedido; `total` que cambia, clave repetida o pagina vacia
  antes de tiempo lanzan el aviso; si `pedir` rechaza, rechaza con ese motivo. Con 120 partidas y `csvText`, 121 lineas.
- `e2e/csv-completo.spec.js`:
  1. `/rondas`: `waitForEvent('download')`, leer el archivo: 203 filas mas la cabecera, empieza con BOM; la primera y la ultima fila (fecha y ronda) son las de la
     API con `limit=200` y con `offset=200`. Consola limpia.
  2. `/rondas/apertura-perdida` (menos de 50): tantas filas como el total, sin pedir otra vez `/api/rounds/`.
  3. Partidas con `/api/matches/` interceptado, que reparte 120 partidas segun `limit` y `offset`: ordenar por Bajas y bajar da 120 filas en ese orden.
  4. El segundo pedido con 500: el aviso a la vista, ningun `download`, el boton otra vez activo y enfocado. Sin `vigilarConsola`: Chromium anota el 500.

**Orden:** vitest en rojo -> `traerTodo` -> `DataTable` -> las dos paginas -> e2e -> `metricas.md`.

**Puede romperse:** las otras tablas con `csvName` no pasan `csvTodas`: su boton tiene que quedar identico (`logica.test.js`). La 168 y la 169 (en papel)
tocan `Rondas.jsx` en otros bloques: la segunda se adapta.

**Verificacion manual:** en Excel, contar las ganadas del archivo de `/rondas` y comparar con la cuenta de arriba.

Skills: no aplica (reusa el CSV que la app ya tiene).
Skills del repo: testing-strategy (el armado y sus fallas en vitest; la descarga real en e2e; nada en Django porque la API no cambia)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2332Z-r6it31, sobre dev ac5dd981, con la 160 y la 165) El diseno completo. No toca `backend/`; sin dependencias.

**Quedo:** `traerTodo.js` junta las paginas de a 200, una detras de otra; `DataTable` acepta `csvTodas` y, con ella, dibuja `DescargarTodas` (el boton
con espera y aviso); `Rondas.jsx` y `Matches.jsx` la pasan solo con mas de 50.

**Criterio -> test:**
- Todas las filas, en orden, con tipo, resultado y filtros: `csv-completo.spec.js`, «el CSV de Rondas trae todas las encontradas…» (203, bajadas
  desde la segunda pagina, contra la API) y «lleva el tipo, el resultado y los filtros puestos» (70 filas y los parametros del pedido).
- Mismo formato y escape: pasa por el mismo `csvText`; `traerTodo.test.js`, «con 120 partidas el CSV trae las 120…», y el BOM en el e2e.
- 50 o menos, como hoy: «con una sola pagina baja lo que se ve, sin volver a pedir la lista».
- Excluida fuera de Rondas: `find_rounds` sale de `base_queryset`, que ya cubre `test_excluir_partida.py`; sin test nuevo. En Partidas sigue saliendo.
- Partidas: «el CSV de Partidas sale entero y con el orden de la tabla» (120 repartidas por una API interceptada, ordenadas por Bajas).
- Falla o tarda: «si la descarga falla lo dice, no baja nada y se puede reintentar» y los cuatro casos de `traerTodo.test.js`.

**Rojo antes del codigo:** 7 de los 8 de vitest contra un `traerTodo` que pedia una sola pagina (el octavo, un pedido por vez, pasaba) y 4 de los
5 e2e (el quinto fija lo de hoy). Dos de esos e2e fallaban ademas por la prueba misma: en `seed_demo` no hay rondas de ataque perdidas y
la cabecera se busca por `th`. Corregidos los dos, sin volver a verlos en rojo con el codigo viejo: los respaldan las mutaciones.
**Mutaciones** (cuatro, cada una hace caer su e2e): sin el freno al segundo Enter, sin ordenar el conjunto, `filasDeRondas` pagina por pagina y
`csvTodas` tambien con una sola pagina.

**Desvios:** el `title` suma «para abrirlas en Excel», como el del boton de siempre; `.table-tools` envuelve para que el aviso entre en 375 px (mirado
en Chromium); una regla de `:hover` para que el boton en espera no parezca activo; una frase en el README. La regla de `:hover` es la misma
que pide la 169: la segunda en llegar la encuentra hecha.

**Limites:** si la busqueda cambia mientras baja, el archivo es el de la busqueda del clic. El aviso de una falla queda hasta volver a apretar.

**Para fusionar con la 168:** las dos tocan `Rondas.jsx` (alli, el enlace de cada fila); aca cambian la llamada a `useApi` y las props de `DataTable`.

`verificar.sh`: VERDE 2a8a93ec1 (1666 tests backend, 621 vitest, 200 e2e). Despues solo cambio esta ficha.

Skills: no aplica.
Skills del repo: test-driven-development (rojo, arriba), modern-web-guidance (`accessibility`: `aria-disabled` conserva el foco y la region anuncia la falla,
no el «Descargando…»), ux-copy (que paso, el motivo y que hacer), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-24 sobre 64aab9e4

(revisor 20261224T0004Z-r6it32) Pasada propia a ciegas con `revision.md`, sin subagentes; la ficha se leyo despues, contra los criterios. dev
3bcf0b63 fusionado sin conflictos (160 y 166).

- [estilo] [LOW] `README.md`
  Que pasa: el archivo entero paso de CRLF a LF y el diff muestra 966 lineas por una sola frase; «Desvios» no lo dice.
  Como reproducirlo: `git show origin/dev:README.md | grep -c $'\r'` da 483 y en la rama 0. No cambia lo que se lee y el resto de los archivos del
  diff ya esta en LF; el costo es el `git blame` del README. Ninguna rama abierta lo toca.
  Arreglo sugerido: devolverle el CRLF (`sed -i 's/$/\r/' README.md`) si otro cambio vuelve a abrir la rama. No la frena.

**Lo que se probo,** en Chromium contra la API de verdad: 430 partidas y 842 rondas contables, de a tres con la misma fecha y hora:
- Rondas: 842 filas en el archivo, iguales y en el mismo orden que la API leida de a 37; con `side=Attack&map=bank`, 141 de 141.
- Partidas: 430 de 430, iguales a la API; con un resultado elegido, 215 y la pagina dice 215. Un mapa llamado `=HYPERLINK(1)` sale con apostrofo.
- Paginar mientras baja: el boton sigue en «Descargando…» y sale una sola descarga, con tres pedidos. Consola limpia y ningun traceback.
- El orden de las dos listas desempata en el backend (`-played_at, -id` y ademas `-number`), asi que las paginas no se pisan.

**Criterios:** los cinco tienen test. El diff sale de `archivos:` solo en `styles.css` y `README.md`, los dos en «Desvios».

**Test agregado** (verde): `una partida borrada a mitad de camino no pasa por completa`. Cubre un hueco: sin comparar el total entre pedidos, no caia
ningun test y el archivo saldria con una fila de menos.

**Mutaciones** en `traerTodo.js`, cuatro: sin mirar repetidas, sin cortar en la pagina vacia y de a 500 caen; sin comparar el total sobrevivia, y cae con
el test nuevo.

**Para la QA:** choca con la 168 en `Rondas.jsx` y `metricas.md`: la segunda en llegar lo resuelve.

`verificar.sh`: VERDE 64aab9e42 (1686 tests backend, 622 vitest, 200 e2e). Despues solo cambio esta ficha.

Skills: no aplica.
Skills del repo: verification-before-completion (salidas de arriba).
OMC: plan=— · revisión=1 hallazgo (0 arreglados: LOW; pasada propia de los dos ejes, sin subagente) · verificación=—

Veredicto: aprobar

## QA 2026-12-24 sobre e8509c62

(qa 20261224T0026Z-r6it35) dev 6844e916 (la 168) fusionado: chocaba en `Rondas.jsx` y `metricas.md`, y quedan las dos cosas, el enlace al recorrido y el
CSV entero. El README volvio a CRLF: el hallazgo de la revision queda resuelto y el diff son dos lineas. `runserver` y Chromium sobre cuatro bases:
vacia, de borde (con `factories.py`), `seed_demo` y una de 1160 partidas y 8120 rondas.

- **Rondas enteras (1):** el archivo contra un SQL aparte, fila por fila (fecha, ronda, bajas y orden): 203 de 203, 70 de 70 (muerte sin trade en
  defensa) y 116 de 116 (ranked, ganadas); con la base grande, 8120, 2800 y 4640. Las «Ganada» del archivo, 116 y 4640, son las de la cuenta de arriba.
- **Formato (2):** BOM, punto y coma y tildes; un sitio con comas y ñ queda en una sola columna.
- **Excluida y una pagina (3):** 6 rondas y 4 partidas en la base de borde bajan sin pedir de nuevo; en la vacia no hay boton.
- **Partidas (4):** 29 de 29 y 1160 de 1160.
- **Falla o tarda (5):** excluida una partida entre el primer pedido y el segundo: «La lista cambió mientras se bajaba. Prueba de nuevo.», ningun
  archivo, y el reintento baja y borra el aviso. 8120 rondas tardan 2,5 s.
- **Con la 168:** abrir la ronda 51, «Volver a la lista» y bajar desde la pagina 2 trae las 203.
- **Mutaciones:** tres, y las tres caen: el aviso sin mostrar, pedidos de a 50 (e2e) y sin mirar repetidas (vitest).
- **Chunk inicial:** 206,09 -> 206,69 kB.
- **Accesibilidad** a 1280, 375 y 320: el foco sigue en el boton, contorno de 2 px, 28 px de alto, aviso a 5,7 de contraste, sin desborde. Minor: con la app
  cerrada el motivo sale en ingles («Failed to fetch»). Va a `ALCANCE.md`, con las columnas de Partidas que ya salian crudas (fecha con `T`, resultado «si»).

`verificar.sh`: la del commit de entrega, en el PR.

Skills: query-discipline (de turno, skillsf99: paginas de a 200 con offset y su orden total, medidas con volumen).
Skills del repo: accessibility-review (0 Critical, 0 Major, 1 Minor); validate-data (filas y ganadas recalculadas con SQL, 0 distintas);
verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: los cinco criterios con evidencia)

## Para el humano

(nada)
