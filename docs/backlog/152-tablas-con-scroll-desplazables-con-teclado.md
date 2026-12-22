# 152. Tablas con scroll desplazables con teclado

estado: propuesto
candado: arquitecto 2026-12-22T01:58Z
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#149 (estudio de UX R6-3, WCAG 2.1.1)
archivos: frontend/src/components/ui.jsx, frontend/src/navegacionRondas.js, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6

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

## Para el humano

(nada)
