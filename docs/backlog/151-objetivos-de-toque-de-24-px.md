# 151. Enlaces y botones de orden de 24 px o mas

estado: propuesto
candado: arquitecto 2026-12-22T02:08Z
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#148 (estudio de UX R6-2, WCAG 2.5.8)
archivos: frontend/src/styles.css, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6

## PR

## Que gana quien usa la app

Los enlaces de nombres y de mapas (16 a 17 px de alto), el chip del jugador
(23 px) y los botones de orden de columna (23x29 px) se pueden tocar sin
errar en pantallas tactiles y con puntero impreciso.

## Criterios de aceptacion

- [ ] Los enlaces dentro de tablas (`td a`) y el chip del jugador tienen un
      area de toque de al menos 24 px de alto (padding vertical o
      `min-height`, sin cambiar el alto de fila mas de lo necesario).
- [ ] `.th-orden` mide al menos 24x24 px.
- [ ] e2e o script de Chromium en 1280 px y en 390 px de ancho sobre
      `seed_demo`: en Resumen, Partidas y el detalle de una partida ningun
      `a` ni `button` visible mide menos de 24 px de alto, salvo los que
      WCAG 2.5.8 exceptua (en linea dentro de un parrafo); la lista de los
      que quedan va en la ficha.
- [ ] Las tablas no cambian de columnas ni de datos: los e2e existentes
      siguen verdes sin tocar sus numeros.

## Fuera de alcance

- Rediseño de las tablas o de la barra (ficha 155).

## Para el humano

(nada)
