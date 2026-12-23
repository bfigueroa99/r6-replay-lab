# 170. El CSV de Rondas y Partidas trae todo lo encontrado, no solo la pagina

estado: en curso 2026-12-23
candado: dev 2026-12-23T23:59Z
rama: claude/equipo-dev/170-csv-de-todas-las-rondas-encontradas
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: QA de la 159 (20261223T2127Z-r6it22): con 146 rondas encontradas, «Descargar CSV» baja 50
archivos: frontend/src/traerTodo.js, frontend/src/traerTodo.test.js, frontend/src/components/ui.jsx, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/src/buscadorRondas.js, frontend/e2e/csv-completo.spec.js, docs/metricas.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29, dev 20261223T2332Z-r6it31

## PR

## Que gana quien usa la app

El CSV de Rondas trae todas las que encontraste, no las 50 de la pagina a la vista. Hoy el archivo sale cortado sin decirlo: quien
lo suma en Excel saca un winrate de otra muestra que el que lee arriba.

## Criterios de aceptacion

- [ ] En Rondas, con mas de 50 encontradas, el CSV trae tantas filas como dice la cuenta de arriba, en el mismo orden, con el tipo,
      el resultado y los filtros puestos. e2e con `seed_demo` sin tipo: 203 filas, contando la descarga.
- [ ] Mismas columnas, mismo formato (punto y coma, coma decimal, tildes) y mismo escape de formulas que las otras tablas.
- [ ] Una partida excluida no aparece. Con 50 o menos, el archivo es el de hoy.
- [ ] Lo mismo en Partidas, que tambien pagina de a 50 con el mismo boton (`Matches.jsx`). Test con mas de 50 partidas.
- [ ] Si la descarga falla o tarda, la pagina lo dice; no baja un archivo a medias.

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

## Revision

## QA

## Para el humano

(nada)
