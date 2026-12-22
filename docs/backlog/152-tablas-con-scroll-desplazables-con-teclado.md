# 152. Tablas con scroll desplazables con teclado

estado: revisado
candado: qa 2026-12-22T15:44Z
rama: claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#149 (estudio de UX R6-3, WCAG 2.1.1)
archivos: frontend/src/tablaDesplazable.js, frontend/src/tablaDesplazable.test.js, frontend/src/components/ui.jsx, frontend/src/styles.css, frontend/e2e/tablas-con-teclado.spec.js, frontend/src/components/useTablaDesplazable.js, frontend/src/components/MatrizDuelos.jsx, frontend/src/pages/Comparar.jsx
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0123Z-ciYoKui, dev 20261222T1125Z-cS1oMMZ, revisor 20261222T1219Z-cV7Yoww, dev 20261222T1250Z-cXWXyNq, revisor 20261222T1331Z-ci46UgC

## PR

## Que gana quien usa la app

Quien usa el teclado puede desplazar las tablas anchas (`.table-wrap`) que hoy
solo se mueven con mouse o tactil.

## Criterios de aceptacion

- [ ] El contenedor `.table-wrap` de `DataTable` (`ui.jsx`) tiene
      `tabIndex={0}`, `role="region"` y un `aria-label` con el titulo de la
      tabla (o "Tabla" + el titulo del panel), solo cuando la tabla
      desborda o siempre si no se puede medir sin costo (decision del
      Arquitecto, anotada).
- [ ] Con el foco en el contenedor, flecha derecha e izquierda desplazan la
      tabla (lo que ya permite `pasoDeTecla`, que deja la flecha a
      `.table-wrap`); en el detalle de partida no cambian de ronda. e2e en
      390 px de ancho.
- [ ] axe `scrollable-region-focusable` sin nodos en Resumen y en el
      detalle de una partida a 390 px (QA, Chromium).
- [ ] El contorno de foco del contenedor se ve (2 px, como la ficha 150).

## Fuera de alcance

- Cambiar que columnas tiene cada tabla.

## Diseno

(arquitecto 20261222T0123Z-ciYoKui, sobre dev c6a94dd) Filtros duros: pasa (solo frontend, sin
red, sin dependencias, sin POST ni migracion). Una forma obvia, con precedente (`ResizeObserver` en
`Rueda.jsx`, la tecla ya cedida en `navegacionRondas.js`): sin consenso ni arena.

**Implementar despues de que #140 se mergee**: comparte `frontend/src/styles.css` con la rama de la
140 (`revisado`). Choque de contexto, no de logica.

**Decision anotada (criterio 1): solo cuando desborda.** `DataTable` se usa en 84 lugares y casi
todas las tablas entran en 1280 px; un `tabIndex` fijo sumaria una parada de Tab por tabla, justo lo
que el issue #147 (13 Tab hasta el contenido) se queja. Medir cuesta un `ResizeObserver` por tabla,
el mismo patron de `Rueda.jsx`. Sin `ResizeObserver` (jsdom, navegador viejo) se mide una vez al
montar.

**Archivos y por que:**

- `frontend/src/tablaDesplazable.js` (nuevo), logica pura:
  - `desborda(el)`: `!!el && el.scrollWidth > el.clientWidth + 1` (el +1 absorbe el redondeo de
    subpixeles, que si no da desborde fantasma de 1 px).
  - `etiquetaTabla(titulo, columnas)`: `"Tabla: " + titulo` con el titulo del panel; sin titulo,
    `"Tabla: " + columnas.slice(0, 2).map(c => c.label).join(', ')`; sin nada, `"Tabla"`.
- `frontend/src/tablaDesplazable.test.js`: `desborda` (mas ancho que su caja si; igual o 1 px no;
  `null` no) y `etiquetaTabla` (con titulo, sin titulo con columnas, sin nada).
- `frontend/src/components/ui.jsx`, `DataTable`: `ref` al `div.table-wrap`; un `useLayoutEffect`
  (sobre `[rows, columns]`) que mide con `desborda` y lee el titulo con
  `ref.current.closest('section.panel')?.querySelector('h2')?.textContent` (asi no hay que tocar
  las 84 llamadas), guarda `{ desborda, titulo }` en estado y observa el `div` con
  `ResizeObserver` si existe (`disconnect` al desmontar). Con `desborda`, el `div` lleva
  `tabIndex={0}`, `role="region"` y `aria-label={etiquetaTabla(titulo, columns)}`; sin desborde, nada
  de eso (sin parada de Tab). Importar `useLayoutEffect` y `useRef` junto a `useMemo, useState`.
- `frontend/src/styles.css`: `.table-wrap:focus-visible { outline: 2px solid var(--accent);
  outline-offset: 2px; border-radius: 4px; }` junto a `.table-wrap` (linea ~276). Cuando entre la
  150 (regla global de 2 px) esta regla queda redundante pero igual: no hace falta borrarla.
- `frontend/src/navegacionRondas.js`: sin cambios. `pasoDeTecla` ya devuelve 0 con el foco dentro de
  `.table-wrap` (`closest` incluye al propio elemento), asi que en el detalle la flecha desplaza la
  tabla y no cambia de ronda. Lo cubre el test que ya esta (`navegacionRondas.test.js:58`) y el e2e
  de abajo.
- `frontend/e2e/tablas-con-teclado.spec.js` (nuevo, `test.use({ viewport: { width: 390, height:
  844 } })`, `vigilarConsola`):
  - `una tabla que desborda se desplaza con las flechas`: `goto('/')`; la primera
    `.table-wrap[role="region"]` existe y su `aria-label` empieza con `"Tabla: "`; `focus()`,
    `ArrowRight` tres veces, `scrollLeft > 0`; `ArrowLeft` hasta volver a 0.
  - `en el detalle la flecha desplaza la tabla y no cambia de ronda`: `goto('/partidas/<id>#ronda-1')`
    (id de `/api/matches/?limit=1`); foco en la primera `.table-wrap[role="region"]`, `ArrowRight`:
    la URL sigue en `#ronda-1` y `scrollLeft > 0`.
  - `el foco del contenedor se ve`: con el contenedor enfocado por teclado (`Tab` hasta el, o
    `focus()` tras un `keyboard.press('Tab')` para activar `:focus-visible`), `outlineWidth` `2px`.
  - Consola limpia en los tres.
  Y en 1280 px, un cuarto: `una tabla que entra no suma parada de Tab`: en `/operadores`, ningun
  `.table-wrap` sin desborde tiene `tabindex` (comparar `scrollWidth <= clientWidth + 1` con
  `getAttribute('tabindex') === null`).

**Tests:** vitest de la logica pura; e2e de los cuatro casos. Sin backend.

**Orden:** vitest en rojo -> `tablaDesplazable.js` -> `DataTable` -> CSS -> e2e -> `check.sh`.

**Puede romperse:** e2e que cuentan `Tab` hasta un control (buscar `keyboard.press('Tab')` en
`frontend/e2e/`): a 1280 px no cambia nada salvo en las tablas que ya desbordan; si alguno se mueve,
el arreglo es esperar el control por rol, no ajustar el numero de Tabs. `getByRole('region')` en un
e2e existente podria encontrar mas regiones: buscar `role: 'region'` antes. QA corre axe
`scrollable-region-focusable` a 390 px en Resumen y el detalle (criterio 3).

**Verificacion manual:** en el PC, ventana angosta (o 390 px en las herramientas del navegador):
Tab hasta una tabla ancha, se ve el contorno, las flechas la mueven; en una tabla que entra, Tab
pasa de largo.

Skills: no aplica (patron del repo; la guia `accessibility.md` de modern-web-guidance la lee el Dev).
Skills del repo: testing-strategy (medida y etiqueta en vitest, teclado y foco en e2e a 390 px), accessibility-review (WCAG 2.1.1 y 2.4.7: region nombrada, enfocable solo si desborda).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1125Z-cS1oMMZ, sobre dev 95008a6)

Quedo el diseno completo:

- `tablaDesplazable.js` (nuevo): `desborda(el)` (mas ancho que la caja por mas de 1 px) y `etiquetaTabla(titulo, columnas)` («Tabla: <titulo del panel>», o las dos primeras columnas, o «Tabla»). Vitest: 8 tests.
- `ui.jsx`, `DataTable`: `ref` a `div.table-wrap` y un `useLayoutEffect` que mide con `desborda`, lee el `h2` del `section.panel` que la contiene y observa con `ResizeObserver` (`disconnect` al desmontar). Solo con desborde, el `div` lleva `tabIndex={0}`, `role="region"` y `aria-label`; las tablas que entran no suman parada de Tab. Las 84 llamadas no cambian.
- `styles.css`: `.table-wrap:focus-visible` con contorno de 2 px en `--accent` (la regla global de la 150 todavia no esta en dev).
- `e2e/tablas-con-teclado.spec.js` (nuevo): a 390 px, «una tabla que desborda se desplaza con las flechas», «en el detalle la flecha desplaza la tabla y no cambia de ronda» y «el foco del contenedor se ve con un contorno de 2 px»; a 1280 px, «una tabla que entra no suma parada de Tab» en `/operadores`. Consola limpia en los cuatro.
- `navegacionRondas.js` sin cambios: `pasoDeTecla` ya cede las flechas dentro de `.table-wrap`.

Causa (systematic-debugging, fases 1 a 3): `.table-wrap` tiene `overflow-x: auto` y ningun `tabindex`, y sus celdas con enlaces hacen que el navegador no la vuelva enfocable por su cuenta: con teclado no hay como llegar al scroll. Test que falla primero: el e2e nuevo sobre el build de dev dio 3 en rojo (`.table-wrap[role="region"]`: «element(s) not found») y la guarda de 1280 px en verde, como debe; `npx vitest run src/tablaDesplazable.test.js` en rojo (`Failed to load url ./tablaDesplazable.js`). Despues del codigo, 4 e2e y 8 vitest en verde. Sin `omc-test-engineer`: el test que falla lo fijaba el diseno.

Desvios del diseno:
- El efecto depende de `hayFilas` y no de `[rows, columns]`: 63 llamadas pasan `columns` en linea y el efecto corria en cada render (revision ciega, LOW). El observador mira tambien la `<table>`, asi un contenido que se ensancha sin cambiar la caja se ve (LOW). Con el foco adentro, la tabla no pierde la parada aunque deje de desbordar: si no, el foco caia al `body` (LOW).
- `etiquetaTabla` recorta espacios del titulo y salta columnas sin `label`.

Revision ciega (eje de estandares, `revision.md`, subagente con el archivo de `omc-code-reviewer`): aprobar, 3 LOW; los 3 corregidos.

Verificacion: `verificar.sh` VERDE 49d4d0c09 en 214s (1472 tests backend, 501 vitest, 136 e2e).

Verificar en el PC: ventana angosta (o 390 px en las herramientas del navegador), Tab hasta una tabla ancha del Inicio: se ve el contorno y las flechas la mueven; en una tabla que entra, Tab pasa de largo.

Skills: modern-web-guidance (`guides/accessibility/accessibility.md`: region con nombre, foco visible, enfocable solo lo que hace falta).
Skills del repo: systematic-debugging (causa antes del arreglo), test-driven-development (rojo visto en vitest y e2e), accessibility-review (WCAG 2.1.1 y 2.4.7), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=3 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre 7f3b177

(revisor 20261222T1219Z-cV7Yoww; la rama con `origin/dev` b2c6660 fusionado, que trae la 150; `styles.css` se fusiono solo)

Veredicto: corregir -> `con hallazgos` (por el HIGH del eje de intencion: el criterio 3 no se cumple en el detalle).

Partida en verde: `verificar.sh` VERDE 7f3b17702 en 318s (1472 tests backend, 501 vitest, 139 e2e).

Revision a ciegas en dos ejes (`revision.md`; diff de ~200 lineas), cada uno con un subagente que siguio el archivo de `omc-code-reviewer` (el tipo no existe en la sesion): estandares, aprobar con 3 MEDIUM y 3 LOW; intencion, corregir con 1 HIGH, 1 MEDIUM y 1 LOW. Sin seguridad: solo frontend, sin POST, red ni dependencias.

Confirmados por el lider:
- [intencion] HIGH `frontend/src/components/MatrizDuelos.jsx:10` y `styles.css` (`.matriz-scroll`): en el detalle a 390 px la segunda matriz desborda (`scrollWidth` 338 contra `clientWidth` 332 en `/partidas/29`, 28, 20, 10 y 1 de `seed_demo`) y no tiene nada enfocable adentro (0 `a`, `button` ni `[tabindex]`): es justo el nodo que axe `scrollable-region-focusable` marca, y el criterio 3 pide 0 en el detalle a 390 px. `pasoDeTecla` ya le cede las flechas (`navegacionRondas.js:11`), pero no se puede llegar a ella con Tab. Arreglo: sacar la medicion de `DataTable` a un hook (`useTablaDesplazable(ref)`) y aplicarlo tambien a `.matriz-scroll`, con su `aria-label` («Tabla: Duelos de la partida» o el titulo que tenga); e2e a 390 px que la enfoque y la desplace.
- [bug] MEDIUM `frontend/src/components/ui.jsx:227`: en un panel con varias tablas todas toman el primer `h2` del panel y quedan como regiones con el mismo nombre; el `h3` que nombra cada tabla no se usa. Medido a 390 px: `/operadores` («Repetir o cambiar tras perder»), `/companeros` («Rondas que tu equipo ganó sin ti», «Clutches»), `/duelos` («Ventaja numérica tirada») y `/coach` («Dónde quedas fuera de posición»), dos regiones o mas con el mismo `aria-label`. Arreglo: el encabezado mas cercano antes de la tabla dentro del panel (`h3` o `h2`), y el `h2` del panel solo si no hay otro; vitest de la eleccion y e2e que afirme nombres distintos en `/companeros`.
- [test] LOW `frontend/e2e/tablas-con-teclado.spec.js:41`: `expect(page.url()).toMatch(/#ronda-1$/)` no prueba «no cambia de ronda»: cambiar de ronda no reescribe el hash. Mutacion: sin `.table-wrap` en `CON_SCROLL` el test cae igual, pero por `scrollLeft` (el `preventDefault`), no por esa linea. Arreglo: afirmar que `#rondas .round-tab.active .n` sigue en «R1», como `accesibilidad.spec.js:281`.
- [test] LOW `frontend/e2e/tablas-con-teclado.spec.js:48-62` y [estilo] LOW `frontend/src/styles.css:301`: con la regla global `:focus-visible` de la 150 ya en dev, `.table-wrap:focus-visible` repite contorno y separacion; el test de 2 px pasa sin ella. Arreglo: dejar solo `border-radius: 4px` (o quitarla) y, si queda, afirmar el radio.
- [intencion] LOW `frontend/src/pages/Comparar.jsx:98`: un `.table-wrap` escrito a mano fuera de `DataTable` queda sin teclado. Fuera de las paginas del criterio 3; con el hook de arriba cuesta una linea.

No confirmado (no reproducido): una tabla que deja de desbordar con el foco adentro conserva la parada despues del blur hasta el proximo resize (LOW, estandares). Si el Dev pasa a un hook, medir tambien en `blur` lo cierra.

Ficha: criterio 1 cubierto (e2e de 390 px y de 1280 px, vitest de `desborda` y `etiquetaTabla`), salvo nombres repetidos (MEDIUM); criterio 2, desplazamiento cubierto, «no cambia de ronda» solo indirecto (LOW); criterio 3 falla en el detalle por `.matriz-scroll` (HIGH); criterio 4, 2 px cubiertos por la regla global. Diff dentro de `archivos:`; sin `console.log`; textos sin tildes que falten.

Skills del repo: omc (receta 2 en dos ejes; 1 HIGH, 1 MEDIUM y 4 LOW confirmados), verification-before-completion (verde y medidas a la vista en este turno).
OMC: plan=— · revisión=1 HIGH, 1 MEDIUM y 4 LOW (0 arreglados, confirmados) · verificación=—

## Arreglo de hallazgos 2026-12-22

(dev 20261222T1250Z-cXWXyNq, sobre la rama en 5bb7482, que ya trae dev b2c6660)

Los de la revision del 2026-12-22 sobre 7f3b177:
- HIGH `.matriz-scroll` sin teclado: la medicion salio de `DataTable` a `components/useTablaDesplazable.js` (`useTablaDesplazable(clave)` devuelve el `ref` y `{ desborda, titulo }`; `atributosDeRegion` da `tabIndex`, `role` y `aria-label` solo con desborde). `MatrizDuelos.jsx` lo usa en cada matriz: la que desborda a 390 px es una region «Tabla: Matriz de duelos, <h3>», enfocable y desplazable con las flechas sin cambiar de ronda.
- MEDIUM regiones con el mismo nombre: el nombre sale del encabezado mas cercano antes de la tabla dentro del panel (`tituloCercano` en `tablaDesplazable.js`); si es un `h3`, lleva delante el `h2` del panel, porque dos paneles de Duelos repiten «Por estado exacto» (hallazgo de la revision ciega de este arreglo).
- LOW «no cambia de ronda»: el e2e afirma que `#rondas .round-tab.active .n` sigue en «R1», como `accesibilidad.spec.js:281`.
- LOW contorno repetido: `.table-wrap:focus-visible` (y `.matriz-scroll`) quedan solo con `border-radius: 4px`; los 2 px son la regla global de la 150 y el e2e de 2 px los sigue afirmando.
- LOW `Comparar.jsx:98`: su `.table-wrap` usa el mismo hook (una linea mas el `ref`).
- No confirmado (parada que queda tras el blur): el hook vuelve a medir en `blur`.

Tests: vitest de `tituloCercano` (6) en rojo antes del codigo («tituloCercano is not a function», y despues 5 en rojo al cambiar a `{ nivel, texto }`); e2e nuevos a 390 px «la matriz de duelos que desborda tambien se desplaza con las flechas» y «las tablas de un mismo panel no se llaman igual en» `/companeros`, `/operadores`, `/duelos` y `/coach`, los dos primeros en rojo sobre la rama sin arreglo (matriz sin `role`; 9 regiones con 5 nombres en `/companeros`). El e2e de 1280 px caia una vez de cada varias por medir antes de que llegaran los paneles: ahora espera con `expect.poll` a que haya tablas que entran (no cambia lo que afirma); el de nombres espera a que el numero de paneles se quede quieto y no haya `.loading`.

Desvios: `archivos:` suma `components/useTablaDesplazable.js`, `components/MatrizDuelos.jsx` y `pages/Comparar.jsx` (los pide el arreglo).

Revision ciega (eje de estandares, `revision.md`, subagente con el archivo de `omc-code-reviewer`): aprobar, 2 MEDIUM y 2 LOW; arreglados los 2 MEDIUM (h3 repetido entre paneles; e2e de nombres que medía antes de cargar) y el LOW del comentario doble. Queda el LOW del titulo que no se recalcula si un encabezado cambia de texto sin cambiar de tamano: hoy no hay tabla que lo sufra.

Verificacion: `verificar.sh` VERDE fd8f4d344 en 216s (1472 tests backend, 507 vitest, 144 e2e).

Verificar en el PC: ventana a 390 px, detalle de una partida: Tab llega a la matriz de duelos si no entra, se ve el contorno y las flechas la mueven sin cambiar de ronda.

Skills: no aplica (patron del repo). `modern-web-guidance` no se leyo en este arreglo: se siguio el diseno y la revision.
Skills del repo: test-driven-development (rojo visto en vitest y en los dos e2e nuevos), accessibility-review (WCAG 2.1.1, 2.4.7 y regiones con nombre distinto), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=2 MEDIUM y 2 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre 7274b3c6

(revisor 20261222T1331Z-ci46UgC, segunda pasada, turno de la rotacion de loops, relevo de chatgpt-glock)

Revision a ciegas (eje de estandares, prompt de `revision.md`, subagente general con el brief de `omc-code-reviewer`): sin hallazgos. Reviso el hook (se llama antes de los retornos tempranos en `DataTable` y `ConB`; el cleanup quita el `blur` y desconecta el `ResizeObserver`; el updater no re-renderiza si nada cambio), la dependencia `clave` de `ConB` (se remonta con `key={b}`), los atributos solo con desborde, el foco que no cae al `body` cuando la tabla deja de desbordar, los nombres de region en los paneles con varias tablas (cada una con su `h3`) y que el e2e del detalle prueba de verdad que la flecha no cambia de ronda. Sin eje de intencion aparte: la primera pasada lo hizo y esta revisa sus arreglos uno por uno.

Hallazgos de la primera pasada, confirmados cerrados por el lider:

- HIGH `.matriz-scroll`: `MatrizDuelos.jsx` usa `useTablaDesplazable`; e2e a 390 px «la matriz de duelos que desborda tambien se desplaza con las flechas».
- MEDIUM nombres repetidos: `tituloCercano` (vitest) y e2e «las tablas de un mismo panel no se llaman igual en» `/companeros`, `/operadores`, `/duelos` y `/coach`.
- LOW «no cambia de ronda»: el e2e afirma `#rondas .round-tab.active .n` en «R1».
- LOW contorno repetido y LOW `Comparar.jsx`: arreglados como dice `## Arreglo de hallazgos`.

Criterios: 1 y 2 cubiertos por vitest y e2e a 390 y 1280 px; 3 (axe a 390 px en Resumen y el detalle) queda para QA, como dice la ficha, con la matriz ya enfocable; 4 cubierto por la regla global de la 150 y el e2e de 2 px. Diff dentro de `archivos:` (con los desvios anotados), sin numeros nuevos, sin `console.log`, identificadores sin tildes.

Queda el LOW que anoto el Dev (el titulo no se recalcula si un encabezado cambia de texto sin cambiar de tamano): no bloquea.

Verificacion: `verificar.sh` VERDE 7274b3c6d en 258s (1472 tests backend, 507 vitest, 144 e2e).

Veredicto: aprobar -> `revisado`.

Skills del repo: verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=0 hallazgos nuevos · verificación=—

## Para el humano

(nada)
