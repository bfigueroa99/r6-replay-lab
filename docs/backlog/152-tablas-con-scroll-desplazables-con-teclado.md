# 152. Tablas con scroll desplazables con teclado

estado: implementado
candado: revisor 2026-12-22 12:19
rama: claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#149 (estudio de UX R6-3, WCAG 2.1.1)
archivos: frontend/src/tablaDesplazable.js, frontend/src/tablaDesplazable.test.js, frontend/src/components/ui.jsx, frontend/src/styles.css, frontend/e2e/tablas-con-teclado.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0123Z-ciYoKui, dev 20261222T1125Z-cS1oMMZ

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

## Para el humano

(nada)
