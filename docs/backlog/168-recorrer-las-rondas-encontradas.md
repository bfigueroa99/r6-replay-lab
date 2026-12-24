# 168. Recorrer las rondas encontradas una tras otra

estado: entregado
candado: -
rama: claude/equipo-dev/168-recorrer-las-rondas-encontradas
tipo: funcionalidad
epica: revision-de-rondas
area: frontend
prioridad: 2
fuente: ALCANCE.md F32, segundo tramo de la ficha 159; «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: frontend/src/recorridoRondas.js, frontend/src/recorridoRondas.test.js, frontend/src/components/BarraRecorrido.jsx, frontend/src/pages/MatchDetail.jsx, frontend/src/pages/Rondas.jsx, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/recorrer-rondas.spec.js, frontend/e2e/buscador-rondas.spec.js, docs/metricas.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2249Z-r6it27, dev 20261223T2257Z-r6it28, revisor 20261223T2331Z-r6it30, qa 20261224T0026Z-r6it35, release 20261224T0026Z-r6it35

## PR

`[equipo-dev][frontend] Recorre las rondas encontradas una tras otra`. Solo frontend: sin migracion, `recompute` ni dependencias. Como probarlo:
abrir `/rondas/apertura-perdida`, entrar a la primera y seguir con «Ronda siguiente». La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

Desde Rondas abres la primera que encontraste y pasas a la siguiente sin volver a la lista, aunque sea de otra partida:
revisar tus 27 aperturas perdidas de corrido. Hoy cada una pide volver atras, buscar por donde ibas y hacer clic de nuevo.

## Criterios de aceptacion

- [x] Al abrir una ronda desde `/rondas`, el detalle muestra una barra con el tipo buscado, el lugar en la lista («3 de 27») y
      los enlaces «Ronda anterior» y «Ronda siguiente». La siguiente es la de abajo en la lista (de la mas nueva a la mas vieja).
- [x] Pasa de una partida a otra y de una pagina del buscador a la siguiente (la 50 y la 51). En la primera y en la ultima, el
      enlace que no lleva a nada no esta, o lo dice, y el foco no cae al `body`. e2e de los dos bordes.
- [x] La lista es la misma que se veia: tipo, resultado y filtros globales. Recargar el detalle la conserva, y «Volver a la
      lista» deja el tipo, el resultado y la pagina donde estaban.
- [x] Abrir la partida por otro camino (Partidas, Tendencias, un enlace pegado sin la busqueda) se ve como hoy, sin barra.
- [x] Moverse a mano a otra ronda de la partida (pestañas, ← →, P) no rompe la barra: sigue diciendo desde que ronda de la lista
      se cuenta. Un lugar que ya no existe (una partida excluida entre medio) no deja la pagina en error.
- [x] e2e con `seed_demo` (`/rondas/apertura-perdida`, 27 rondas) y consola limpia; los enlaces se usan con el teclado.

## Fuera de alcance

- Marcar rondas como vistas o anotarlas (necesita POST: idea F2).
- Buscar por dos condiciones (idea F33) y recorrer las listas cortas de Tendencias o Duelos.
- Cambiar «Partida anterior» y «Partida siguiente», ni las teclas que ya existen.

## Notas del PO

- Verificado en dev 9594fa73: `/api/rounds/` ya pagina con `offset`, asi que la vecina de la ronda N es `limit=1&offset=N±1`; el
  detalle lee el ancla `#ronda-N` (`navegacionRondas.js`) y no lee la query.
- El efecto de `App.jsx` reescribe la query con `CLAVES_DE_URL` solo en las paginas con barra de filtros: mirar que pasa en
  `/partidas/<id>?…` antes de decidir donde viaja la busqueda.
- La ficha 159 acepto perder el resultado y la pagina al volver con Atras; este tramo lo cierra para quien vuelve con el enlace.

## Diseno

(arquitecto 20261223T2249Z-r6it27, sobre dev 1b33c231) El detalle, en `git log`. La busqueda viaja en la query del detalle
(`?rondas=<tipo o todas>&lugar=N&resultado=&<filtros>#ronda-N`), que App no reescribe. La barra pide un solo tramo de `/rounds/`, 15 rondas a cada lado, y
busca la ronda por partida y numero: si la lista se corrio, no se pierde. Al pasar a otra partida el detalle se vuelve a montar, asi que la barra
repone el foco en el enlace usado, o en el texto si era el borde. «Volver a la lista» lleva el resultado y la pagina en el `state`.

Skills del repo: testing-strategy
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2257Z-r6it28, sobre dev 2290460f) El diseno completo, sin tocar `backend/`. Desvio: `POR_PAGINA` vive en `buscadorRondas.js`. En
`buscador-rondas.spec.js` cambian dos `href` esperados: es el contrato nuevo. Pruebas: 11 en `recorridoRondas.test.js`, una en
`buscadorRondas.test.js` y `e2e/recorrer-rondas.spec.js`.

Skills del repo: test-driven-development, ux-copy, modern-web-guidance, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-24 sobre d0d8c9e3

(revisor 20261223T2331Z-r6it30) Aprobar. Dos hallazgos que no frenan (idea T42 de `ALCANCE.md`): si la lista crece mas de 15 rondas con el detalle
abierto, la barra dice que la ronda ya no esta (MEDIUM); si se achica justo 15, falta «Ronda anterior» (LOW). «Volver a la lista» lo recupera.

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=2 hallazgos (0 arreglados; pasada propia de los dos ejes, sin subagente) · verificación=—

## QA 2026-12-24 sobre 57d68916

(qa 20261224T0026Z-r6it35) dev 3bcf0b63 (166) fusionado sin conflictos. `runserver` en Chromium y con `curl`, sobre tres bases: vacia, de
borde (hecha con `factories.py`: dos partidas a la misma hora, una de una sola ronda, una sin rondas, una ronda sin ganador) y `seed_demo`.

- **Barra, lugar y vecinas (1 y 2):** en las 108 busquedas posibles (9 tipos, 3 resultados, 4 juegos de filtros), las 2724 rondas de
  `seed_demo` y las 45 de borde dan el lugar, el total, la anterior y la siguiente que da un SQL aparte. En el navegador, de la 1 a la 27
  y de la 27 a la 1 solo con Enter: 26 de 26 pasos en cada sentido, con la ronda abierta y el foco bien. Con una sola ronda no hay enlaces de paso.
- **Misma lista (3):** un sitio con coma, tilde y ñ se recorre y vuelve puesto; pestaña nueva y Atras y Adelante siguen la lista.
- **Otro camino (4):** `lugar=-1`, `lugar=1e3` y `rondas=` vacio: sin barra. `lugar=999999` y sin ancla: «Esta ronda ya no está en la lista.»
- **A mano, lista corrida, API caida (5):** `/rounds/` en 500 deja el detalle entero; con la API a 400 ms, seis Enter seguidos terminan en una
  ronda que coincide con su lugar. Partida inexistente con la query puesta: la pagina de siempre.
- **e2e, teclado y consola (6):** consola limpia. `curl` con `offset=-1`, `abc` y `999998`, `limit=0`, `until=foo`, filtros vacios y `page=-1`: 200.
- **Mutaciones:** cinco. Caen «todas» sin traducir, offset negativo, lugar de la anterior y foco del borde. Sin la guarda de `POP` pasaba todo: sumado el
  e2e «recargar y Atras no mueven el foco a la barra», que sin ella cae.
- **Consultas:** 3 por paso, sin importar cuantas rondas traiga. Con 8120 rondas tuyas, 5 ms al principio de la lista y 8 ms al final.
- **Chunk inicial:** 205,99 -> 206,09 kB. `MatchDetail` 22,66 -> 24,01 kB.
- **Accesibilidad:** contraste 12,9 a 14,2; foco visible de 2 px; botones de 32 px; sin desborde a 1280, 768, 375 y 320. Minor (WCAG 4.1.3): al pasar a otra
  ronda de la misma partida el foco no cambia y un lector no anuncia el lugar nuevo. Va a `ALCANCE.md`.

`verificar.sh`: VERDE 751240c13 (1666 tests backend, 625 vitest, 201 e2e), antes de fusionar dev. La del commit de entrega, en el PR.

Skills: query-discipline (de turno, skillsf99: consultas por paso, plan y offset hondo con volumen).
Skills del repo: accessibility-review (0 Critical, 0 Major, 1 Minor); validate-data («N de M»: 2769 lugares recalculados con SQL, 0 distintos);
verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: los seis criterios con evidencia)

## Para el humano

(nada)
