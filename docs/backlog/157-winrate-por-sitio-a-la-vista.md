# 157. Winrate por mapa y sitio, por lado, a la vista

estado: entregado
candado: -
rama: claude/equipo-dev/157-winrate-por-sitio-a-la-vista
tipo: funcionalidad
epica: paridad-referencia
area: fullstack
prioridad: 2
fuente: ALCANCE.md R7 (Investigador 20261221T2046Z-crmpqE6, aurelix.app/features); `aggregates.by_site` ya existe y solo lo usan el Coach y el CSV desde que se retiro la pagina de mapas (096fd52)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_mapa_y_sitio.py, backend/tests/test_excluir_partida.py, frontend/src/mapaYSitio.js, frontend/src/mapaYSitio.test.js, frontend/src/components/MapaYSitio.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261222T1331Z-ci46UgC, arquitecto 20261223T1646Z-r6it01, dev 20261223T1717Z-r6it05, revisor 20261223T1814Z-r6it11, qa 20261223T1800Z-r6it09, release 20261223T1800Z-r6it09

## PR

Titulo: `[equipo-dev][fullstack] Winrate por mapa y sitio, por lado, a la vista`

### Que cambia

Tendencias suma el panel «Por mapa y sitio»: una fila por mapa (con su versión), sitio y lado, con rondas, ganadas,
perdidas y winrate. Dice en qué sitio de qué mapa pierdes más; la app ya calculaba el número, pero desde que se retiró
la página de mapas solo salía en el CSV y en el Coach.

### Por que esto y no otra cosa

Ficha 157 (épica paridad-referencia, idea R7 de `ALCANCE.md`). Agregarle el lado a `by_site` cambiaba las filas del CSV
y del Coach: va una función vecina con la misma regla de winrate. Tabla y no barras, porque se busca un sitio entre 14
filas o más.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega.
- Tests nuevos: `tests.test_mapa_y_sitio` (11: una fila por mapa, sitio y lado; suma contra el CSV; ronda sin ganador;
  sin sitio o sin lado; versiones; borde de 14 y 15; orden; filtros; vacío; una consulta; API), `rounds-by-site` en
  `test_excluir_partida.py`, `mapaYSitio.test.js` (4) y el e2e «Tendencias muestra el winrate por mapa y sitio».
- QA: recuento propio igual a la API en 9 de 9 casos sobre tres bases; bordes de la API; Chromium a 1280, 640 y 375 px;
  contraste mínimo 5,71:1; mutación.
- OMC: revisión=0 hallazgos [dev] · revisión=1 LOW (0 arreglados) [revisor] · verificación=PASS [qa]. Todas en pasada
  propia, sin subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  sql-queries, accessibility-review, design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Queda un LOW: si una misma versión de mapa tiene dos nombres guardados (`overrides.json`
editado a mano y sin `retag`), el sitio sale en dos filas, igual que en el CSV. El winrate histórico en el detalle de
partida es la idea R8.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/tendencias`: «Por
mapa y sitio» con 14 filas, Club House, B Church, B Arsenal Room en ataque primero (23 rondas, 100 %), y 5 filas con `*`.

### Para el humano

Aviso, no frena: la tabla vive en Tendencias por elección del equipo y es reversible. Si la prefieres en Operadores o en
el Resumen, escríbelo en `## Para el equipo` de `ESTADO.md`.

### Candidatos descubiertos

Ideas para `ALCANCE.md`: el sitio legible en el teléfono y cada sitio contra tu resto del mismo lado.

## Que gana quien usa la app

Ver en una tabla, por mapa (con su version) y sitio, cuantas rondas jugaste, cuantas ganaste y tu winrate, separado en ataque y defensa: saber en que sitio de que mapa pierdes mas, que es lo primero que muestra la referencia. Hoy ese numero lo calcula la app pero no lo muestra ninguna pagina.

## Criterios de aceptacion

- [x] Un panel «Por mapa y sitio» en Tendencias (decision reversible del PO: ver `## Para el humano`) con una fila por mapa (etiqueta de version como el resto de las pantallas, ficha 74), sitio y lado: rondas, ganadas, perdidas y winrate; ordenable como las demas tablas (`DataTable`).
- [x] El numero sale de `by_site` (o de una variante que agrega el lado, `round__my_side`), calculado sobre las filas ya importadas, sin columnas nuevas ni migracion; respeta los filtros globales (fecha, mapa, tipo de partida, lado, operador, excluidas) igual que el CSV `sitios`. Test de backend con un fixture de dos sitios y dos lados que fije rondas, ganadas y winrate de cada fila.
- [x] Las rondas sin sitio (`site` vacio) no aparecen, y una ronda sin ganador cuenta como dice `docs/metricas.md` para el winrate de ronda; si la regla existente es otra, se usa la existente y se anota.
- [x] Muestra minima: las filas con menos rondas que la minima de mapa de `metricas.md` se ven atenuadas o se esconden con el mismo criterio que ya usa la app para mapas; estado vacio con el texto de `textoSinFilas`.
- [x] Fila en `docs/metricas.md` si el winrate por sitio y lado no la tiene todavia; e2e que abra Tendencias con `seed_demo` y vea al menos una fila con su sitio y su lado.

## Fuera de alcance

- Mostrar el winrate historico del sitio en el detalle de partida (idea R8 de `ALCANCE.md`).
- Cambiar el panel «Por sitio» de Operadores (operador contra el resto en ese sitio, ficha 93) o las señales del Coach que usan `by_site`.
- Mapas de calor o posiciones: el `.rec` no las trae.

## Diseno e Implementacion

(arquitecto 20261223T1646Z-r6it01; dev 20261223T1717Z-r6it05) `by_site_side` debajo de `by_site`, que no se toca, en
`/api/rounds/by-site/`, y el panel en `MapaYSitio.jsx`. La regla es la de `by_site`: una ronda sin ganador cuenta en
Rondas y baja el winrate. Muestra chica con `*` bajo 15 rondas, sin ocultar. Desvios: sin `orden` en las filas, el texto
vacio va en el componente y el gris sale de `var(--muted)`. El detalle, en `git log` de esta ficha.

## Revision 2026-12-23 sobre 29bcf66a

(revisor 20261223T1814Z-r6it11) Aprobar. 1 LOW sin corregir: una misma version de mapa con dos nombres guardados sale en
dos filas con la misma `clave`, como en `by_map` y `by_site`; se arregla agrupando sin el nombre en las tres a la vez.

## QA 2026-12-23 sobre 2da9b223

(qa 20261223T1800Z-r6it09) Bases propias en el scratchpad: vacia, `seed_demo` y una armada con `factories.py` (sitio con 15
y 15 rondas por lado, una sin ganador, tres sin sitio o sin lado, dos versiones de un mapa, un sitio de 87 letras,
partida excluida, partida sin rondas, partida de un jugador y un mapa con todas sus rondas sin sitio). `runserver` en
el 8103.

- [x] **Tabla:** en Chromium, 14 filas en el seed con Mapa, Sitio, Lado, Rondas, Ganadas, Perdidas y Winrate; Enter en
      «Winrate» ordena (0 % arriba) y pone `aria-sort`. El CSV baja las filas en el orden que se ve.
- [x] **Numero y filtros:** recuento propio en SQL y Python contra la API, en las tres bases, sin filtro, Ataque y
      Defensa: 9 de 9 iguales, winrate y marca incluidos. A mano: 5/15 = 33.3 %, 9/15 = 60 %, 1/4 = 25 %. Contra el CSV
      `sites`: B Church del seed 23 + 17 = 40 y 23 ganadas. Con `until=foo`, `days=-1`, `days=99999999999`, `side=xx`,
      `map=noexiste`, `operator=%00`, `session=abc` y vacios: todo 200, sin traceback; vecinos igual. La excluida no sale.
- [x] **Sin sitio y sin ganador:** las de sin sitio y sin lado no salen; la sin ganador cuenta en Rondas (15 = 5
      ganadas + 9 perdidas + 1) y baja el winrate, como dice `metricas.md`.
- [x] **Muestra y vacio:** 15 rondas sin marca, 14 y menos con `*` y en gris (la nota lo explica); con `?map=villa`,
      «Ninguna ronda con sitio conocido con estos filtros.». No es `textoSinFilas`, que habla de operadores (Diseno).
- [x] **`metricas.md` y e2e:** las dos filas estan y coinciden con el codigo; el e2e compara todas las celdas.

**Mutacion** (codigo restaurado despues): lado en `side` y no en `round__my_side`, 9 tests en rojo; ordenar por slug, 1;
winrate sobre decididas, 1. Quitar el `.order_by()` vacio no hace caer nada: es equivalente, Django no mete el orden del
modelo en el `GROUP BY`.

**Accesibilidad:** 0 Critical, 0 Major. Tab recorre el CSV y los siete encabezados con foco de 2 px; a 375 px la tabla
es una region con nombre y foco. Contraste: celdas 14.17:1, winrate en gris, nota y ayuda 5.71:1, chip de Ataque 6.43:1.
Consola limpia a 1280, 640 y 375 px. La pagina desborda igual con el panel y sin el (843 px, idea T13).

**Datos:** denominador = todas las rondas del grupo, `n` a la vista, sin promedio de promedios. Chunk inicial 203.89 kB,
sin cambio. Sin migracion, parser, Electron ni `.ps1`: nada que verificar en el PC.

`verificar.sh`: VERDE 2da9b223a (1541 tests backend, 532 vitest, 170 e2e).

Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (en el telefono el sitio baja una palabra por linea y los numeros quedan fuera de la vista: idea para `ALCANCE.md`, no frena), validate-data (5/15, 9/15, 1/4 y 23 + 17 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: 5 criterios VERIFIED)

## Para el humano

- Donde vive la tabla: el PO eligio Tendencias (ya junta cortes del historial: por dia, por partida, por marcador). Alternativas: Operadores (junto a «Por sitio», que es por operador) o una tabla en el Resumen. Es reversible: si prefieres otra pagina, escribelo en `## Para el equipo` y el Arquitecto la mueve.
