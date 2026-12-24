# 168. Recorrer las rondas encontradas una tras otra

estado: aprobado
candado: qa 2026-12-24T00:27Z
rama: claude/equipo-dev/168-recorrer-las-rondas-encontradas
tipo: funcionalidad
epica: revision-de-rondas
area: frontend
prioridad: 2
fuente: ALCANCE.md F32, segundo tramo de la ficha 159; «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: frontend/src/recorridoRondas.js, frontend/src/recorridoRondas.test.js, frontend/src/components/BarraRecorrido.jsx, frontend/src/pages/MatchDetail.jsx, frontend/src/pages/Rondas.jsx, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/recorrer-rondas.spec.js, frontend/e2e/buscador-rondas.spec.js, docs/metricas.md
turnos: po 20261223T2127Z-r6it22, arquitecto 20261223T2249Z-r6it27, dev 20261223T2257Z-r6it28, revisor 20261223T2331Z-r6it30, qa 20261224T0026Z-r6it35

## PR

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

(arquitecto 20261223T2249Z-r6it27, sobre dev 1b33c231) Implementar despues de que #165 se mergee (las dos tocan `MatchDetail.jsx`). Filtros
duros: pasa; no toca el backend. Probado con un spike completo sobre `seed_demo`: teclado, bordes, 50 -> 51, recarga y vuelta en verde, y de
los 191 e2e solo caen los dos de `buscador-rondas.spec.js` que fijan el `href` viejo. Los estilos se
sumaron despues de esa corrida y se miraron con capturas a seis anchos.

**Donde viaja la busqueda: en la query del detalle.** `/partidas/27?rondas=apertura-perdida&lugar=2&resultado=perdida&side=Defense#ronda-4`. App
solo reescribe la query de las paginas con barra de filtros (`usaFiltros`), y `/partidas/<id>` no lo es: la deja intacta. `rondas` es la
clave del tipo, o `todas`; `lugar` empieza en 1; `resultado` va solo si se eligio; los filtros, con `queryDeFiltros`. Sin `rondas` valido o sin
`lugar` valido no hay barra y la pagina es la de hoy.

**`frontend/src/recorridoRondas.js`**, sin React:
- `enlaceDeRecorrido(ronda, busqueda, lugar)`; `busqueda` es `{tipo, resultado, filtros}`.
- `busquedaDeUrl(search)`: `{tipo, resultado, filtros, lugar}` o `null`. Los filtros pasan por `filtrosDeUrl`, que ya valida.
- `paramsDelTramo(busqueda)`: un solo pedido a `/rounds/`, 15 rondas a cada lado del lugar (`MARGEN = 15`): `limit` 31, `offset` `max(0, lugar - 16)`.
- `ubicar(data, matchId, hash, busqueda)`: busca la ronda **por partida y numero** dentro del tramo, no por el lugar de la URL. Da `{lugar, total,
  ronda, anterior, siguiente}` (enlaces o `null`) o `null` si no esta. Por eso excluir o importar una partida entre medio (menos de 15 rondas) corre
  el numero y no rompe el recorrido. El lugar sale de `data.offset`, no del pedido: con la respuesta anterior en pantalla sigue siendo cierto.
- `vueltaALaLista(busqueda, lugar, porPagina)`: `{to, state}`; `state` lleva `resultado`, el `offset` de la pagina que contiene el lugar **actual** y
  `filtrosExactos: true`.

**`frontend/src/components/BarraRecorrido.jsx`**: `<nav aria-label="Rondas encontradas">` con el texto y los enlaces «Ronda anterior», «Ronda
siguiente» y «Volver a la lista». Es un componente aparte que devuelve `null` sin busqueda, para no pedir nada en el resto de los casos.
- Texto: «Perdiste la apertura · 3 de 27: R6» («Todas tus rondas» sin tipo). La ronda sale del ancla de la URL, no de la pestaña elegida: moverse a mano no
  la cambia. Los enlaces llevan `aria-describedby` hacia ese texto, asi el lector dice donde quedaste.
- En la primera y en la ultima el enlace que sobra no se dibuja. Mientras carga, solo el nombre del tipo. Si no esta: «Esta ronda ya no está
  en la lista.» y «Volver a la lista». Si `/rounds/` falla: «No se pudo cargar la lista.» y el mismo enlace; el detalle sigue entero.
- *Foco.* `DetallePartida` lleva `key={id}`: al pasar a otra partida el enlace enfocado se desmonta y el foco cae al `body`. Cada enlace manda
  `state={{ paso: 'siguiente' }}` (o `anterior`) y un efecto, cuando la ronda ya esta ubicada, enfoca el enlace de ese paso con `preventScroll`, o el
  texto (`tabIndex={-1}`) si era el borde. No corre si `useNavigationType()` es `POP`: recargar o Atras no mueven el foco.

**Cambios en lo que existe:**
- `MatchDetail.jsx`: la barra es lo primero **dentro** del panel `#rondas`, antes de «Siguiente ronda perdida»: el ancla desplaza hasta ese panel, y en la
  cabecera quedaria fuera de la vista en cada paso.
- `styles.css`: `.recorrido` (flex con `wrap`, 8 px entre botones de 32 px de alto, cifras tabulares) y `#rondas { scroll-margin-top: 96px }`. Hoy la
  barra de arriba, que es fija, tapa el titulo del panel y taparia la barra nueva; con 96 px se ve entera a 1920, 1280, 1024, 700, 375 y 320.
- `Rondas.jsx`: cada fila lleva su `enlace` (`data.offset + orden + 1`). Al montarse con `PUSH` y `state` de la vuelta, arranca con ese `resultado` y esa
  pagina. **La clave de la pagina inicial se arma con `filtrosDeUrl(search)` y no con `filters`**: tras recargar el detalle, App todavia no leyo la URL en
  el primer render, y con `filters` la clave cambia enseguida y vuelve a la pagina 1.
- `buscadorRondas.js`: `claveDeBusqueda` usa `queryDeFiltros` en vez de `qs`. `qs` depende del orden en que se eligieron los filtros, y la misma busqueda daria
  dos claves.
- `App.jsx`: la condicion del efecto que sincroniza la URL suma `|| location.state?.filtrosExactos` (y `location.state` a sus dependencias). Sin eso, volver
  a una lista sin filtros hereda los que hayas puesto en otra pagina.

**Tests:**
- `recorridoRondas.test.js`: ida y vuelta de `enlaceDeRecorrido` y `busquedaDeUrl` (con filtros, sin tipo, sitio con coma y tilde); `null` con tipo inventado y
  con lugar 0, `abc` o vacio; el offset nunca es negativo; `ubicar` en el medio, en los dos bordes, corrido dos lugares y ausente;
  `vueltaALaLista` con lugar 50 (offset 0) y 51 (offset 50).
- `buscadorRondas.test.js`: `claveDeBusqueda` da lo mismo con los filtros en otro orden.
- `e2e/recorrer-rondas.spec.js`, consola limpia en todos:
  1. `recorre con Enter y el foco sigue en el enlace`: `/rondas/apertura-perdida`, segunda fila, tres Enter; «5 de 27», la pestaña activa y el foco en «Ronda
     siguiente» (hay pasos dentro de una partida y a otra). Flecha derecha: cambia la pestaña y no la barra. Recargar la conserva.
  2. `en la primera y en la ultima el foco va al texto`.
  3. `pasa de la 50 a la 51 y vuelve a la segunda pagina`: `?side=Attack` con Ganadas; recargar en la 51 y volver: «51–», el lado y el resultado puestos.
  4. `volver sin filtros no hereda los de otra pagina`.
  5. `una partida excluida entre medio no deja la pagina en error`: excluye por la API una partida mas nueva y sigue el recorrido; despues, la propia.
     Devuelve las dos en `afterEach`, como `partidas-excluidas.spec.js`.
  6. `sin busqueda valida el detalle es el de siempre`: sin query y con `?rondas=nada`.
- `buscador-rondas.spec.js`: cambian dos `href` esperados (la query nueva). Es el contrato que cambia, no un test que se afloja.

**`docs/metricas.md`**, fila **Buscador de rondas**: una frase: el «3 de 27» del detalle es el lugar en esa misma lista, con los mismos filtros.

**Orden:** helper y vitest -> `Rondas.jsx` y clave -> barra -> `App.jsx` -> estilos -> e2e.

**Puede romperse:** los enlaces de records, Tendencias y Duelos usan `enlaceDeRonda` y no cambian. La 169 (propuesta) tambien toca la paginacion de
`Rondas.jsx`: la que llegue segunda se adapta. Bundle inicial: solo cambia una condicion de `App.jsx`.

**Verificacion manual:** «Perdiste la apertura», abrir la primera y llegar a la ultima solo con Enter.

Skills: make-interfaces-feel-better (de turno, skillsf99: 32 px de alto, cifras tabulares y el ancla que quedaba bajo la barra fija)
Skills del repo: testing-strategy (textos y lugares en vitest; foco, historia y paginas en e2e; nada en Django)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2257Z-r6it28, sobre dev 2290460f) El diseno completo: `recorridoRondas.js`, `BarraRecorrido.jsx` dentro del panel `#rondas`, la
vuelta a la lista en `Rondas.jsx` y `App.jsx`, y la frase en `metricas.md`. No toca `backend/`.

**Criterio -> prueba** (`e2e/recorrer-rondas.spec.js`, salvo donde dice vitest):
1. Barra con tipo, lugar y enlaces: «recorre con Enter, tambien a otra partida, y el foco sigue en el enlace».
2. Otra partida: el mismo. La 50 y la 51: «pasa de la 50 a la 51...». Bordes y foco: «en la primera y en la ultima...».
3. Misma lista, recarga y vuelta: «pasa de la 50 a la 51...» y «volver a una lista sin filtros no hereda los de otra pagina».
4. Otro camino, sin barra ni pedido a `/rounds/`: «sin una busqueda valida el detalle es el de siempre».
5. Moverse a mano: el primero. Lista corrida o ronda excluida: «una partida excluida entre medio...» y vitest «si la lista se corrio...».
6. Todos con la consola limpia; los pasos, con Enter.

**Rojo antes del codigo:** los 11 tests de `recorridoRondas.test.js` (sin modulo) y el de `claveDeBusqueda` con los filtros en otro orden. **Mutaciones**
sobre el e2e: sin `filtrosExactos` cae 1, sin mover el foco 2, con la clave inicial desde `filters` 1, sin `scroll-margin-top` 1. Las dos ultimas pasaban al
principio y las pruebas se reforzaron: la clave solo importa con la pagina ya descargada (volver con Atras y otros filtros puestos), y
`toBeInViewport` no ve que la barra fija tapa el panel (ahora se comparan posiciones).

**Desvios del diseno:** `POR_PAGINA` vive en `buscadorRondas.js`, porque la usan la lista y el detalle. `lugar` acepta hasta seis cifras. En
`buscador-rondas.spec.js` cambian los dos `href` esperados, como decia el diseno.

**Mirado en Chromium** a 1280, 700, 375 y 320 px: la barra queda bajo la cabecera fija, botones de 32 px de alto, sin desborde. Con `/rounds/` en
500 dice «No se pudo cargar la lista.» y el detalle sigue entero. Chunk inicial: 206,1 kB, igual que dev.

**Para la revision:** mientras carga otra busqueda, las filas viejas llevan un instante el tipo nuevo; quien haga clic justo ahi ve «Esta ronda ya no
está en la lista.» y no un error.

Skills: make-interfaces-feel-better (de turno, skillsf99: cifras tabulares para que «9 de 27» y «10 de 27» no muevan los botones, y zonas de clic de
32 px con 8 px entre ellas).
Skills del repo: test-driven-development (rojo antes del modulo), ux-copy (textos del diseno, verbo y destino en cada enlace), modern-web-guidance
(guias locales de foco y scroll miradas por nombre; ninguna aplica a mover el foco tras un cambio de ruta), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-24 sobre d0d8c9e3

(revisor 20261223T2331Z-r6it30) dev ac5dd981 (160 y 165) fusionado sin conflictos. Diff leido con `revision.md` antes que esta ficha.

- [bug] [MEDIUM] `frontend/src/recorridoRondas.js` (`MARGEN`, `ubicar`) y `BarraRecorrido.jsx`
  Que pasa: si la lista crece mas de 15 rondas con el detalle abierto, la barra dice «Esta ronda ya no está en la lista.», y si esta.
  Como reproducirlo: tres partidas excluidas (21 rondas), abrir la fila 25 de `/rondas`, devolverlas por la API (como si la vigia las
  importara) y apretar «Ronda siguiente»: sale ese texto, sin enlaces de paso y con el foco en el `body`. Con 7 y 14 rondas sigue bien.
  Arreglo sugerido: si no aparece en el tramo, pedir una vez uno mas ancho (la API da hasta 200) antes de decirlo; y mandar el foco al texto.
- [bug] [LOW] el mismo `ubicar`
  Que pasa: si la lista se achico justo 15 rondas, la ronda queda primera del tramo y falta «Ronda anterior» aunque no sea la primera.
  Como reproducirlo: la 21 de 203 con `lugar=36` en la URL muestra solo «Ronda siguiente»; con `lugar=35`, los dos.
  Arreglo sugerido: el mismo segundo pedido cuando la ronda cae en una punta del tramo que no es punta de la lista.

Ninguno frena: hacen falta dos o tres partidas nuevas entre un paso y el siguiente, nada se pierde y «Volver a la lista» la recupera. Van como
idea a `ALCANCE.md`.

- **Criterios:** los seis tienen su test. Lo demas aguanta: el orden de la API es total (fecha, partida, numero), asi que la vecina es la de abajo.
- **Barra fija:** de 599 a 1280 px (nueve anchos), al llegar por el ancla y tras un paso, la barra queda siempre debajo de la cabecera.
- **Mutaciones** (vitest): lugar tomado de la URL, sin mirar la partida y la cuenta de la pagina corrida en uno: las tres caen.
- **Archivos y reglas:** el diff no sale de `archivos:`, no toca `backend/`, sin dependencias; UI con tildes, codigo sin tildes.

`verificar.sh`: VERDE d0d8c9e31 (1666 tests backend, 625 vitest, 201 e2e). Despues solo cambio esta ficha.

Veredicto: aprobar.

Skills: cazar-bugs (de turno, skillsf99: la clase «datos que cambian entre dos pedidos» dio los dos hallazgos).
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
