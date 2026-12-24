# 170. El CSV de Rondas y Partidas trae todo lo encontrado, no solo la pagina

estado: entregado
candado: -
rama: claude/equipo-dev/170-csv-de-todas-las-rondas-encontradas
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: QA de la 159 (20261223T2127Z-r6it22): con 146 rondas encontradas, «Descargar CSV» baja 50
archivos: frontend/src/traerTodo.js, frontend/src/traerTodo.test.js, frontend/src/components/ui.jsx, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/src/buscadorRondas.js, frontend/e2e/csv-completo.spec.js, docs/metricas.md, frontend/src/styles.css, README.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2302Z-r6it29, dev 20261223T2332Z-r6it31, revisor 20261224T0004Z-r6it32, qa 20261224T0026Z-r6it35, release 20261224T0026Z-r6it35

## PR

`[equipo-dev][frontend] El CSV de Rondas y Partidas trae todas las páginas`. Solo frontend: sin migracion, `recompute` ni dependencias. Como probarlo:
«Descargar CSV» en `/rondas` y contar las filas. La corrida de `check.sh` del commit de entrega, en el PR.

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

(arquitecto 20261223T2302Z-r6it29, sobre dev 4d4ed48d) El detalle, en `git log`. Las paginas se juntan en el navegador (`traerTodo.js`), de a 200 y una detras de
otra: `export.py` es el camino de scripting y tiene otro formato. Si el total cambia, una fila se repite o falta una pagina, no baja nada y lo dice. `DataTable`
acepta `csvTodas`, que solo se pasa con mas de 50. En Partidas una excluida sigue saliendo, como en su lista; en Rondas no.

Skills del repo: testing-strategy
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2332Z-r6it31, sobre dev ac5dd981) El diseno completo, sin tocar `backend/`. Desvios: el `title` suma «para abrirlas en Excel», `.table-tools`
envuelve en 375 px, una regla de `:hover` para el boton en espera y una frase en el README. Limites: si la busqueda cambia mientras baja, el archivo es
el de la busqueda del clic. Pruebas: `traerTodo.test.js` (9) y `e2e/csv-completo.spec.js` (5).

Skills del repo: test-driven-development, modern-web-guidance, ux-copy, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-24 sobre 64aab9e4

(revisor 20261224T0004Z-r6it32) Aprobar. Un LOW, corregido en la QA: el README habia pasado de CRLF a LF. Sumo el test «una partida borrada a mitad de camino no
pasa por completa».

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (0 arreglados: LOW; pasada propia de los dos ejes, sin subagente) · verificación=—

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
