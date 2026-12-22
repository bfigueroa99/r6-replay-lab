# 150. Saltar al contenido y foco visible

estado: propuesto
candado: arquitecto 2026-12-22 02:05 UTC
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#147 (estudio de UX R6-1, WCAG 2.4.1 y 2.4.7)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0031Z-c9P6Dh3

## PR

## Que gana quien usa la app

Quien usa el teclado llega al contenido de cada pagina con un solo Tab en vez
de 13, y ve siempre donde esta el foco: hoy el contorno es el de fabrica del
navegador (auto, 1 px) y casi no se ve sobre el fondo oscuro.

## Criterios de aceptacion

- [ ] El primer elemento enfocable de toda pagina es un enlace "Saltar al
      contenido", visible al recibir foco y oculto el resto del tiempo, que
      lleva el foco al contenedor principal (`<main id="contenido">` o el que
      ya exista, con `tabIndex={-1}`). e2e: primer Tab enfoca el enlace,
      Enter y el siguiente Tab cae dentro del contenido (no en la barra).
- [ ] Regla global `:focus-visible` con contorno de 2 px en `--accent` y
      separacion de 2 px; `.th-orden` y `.rueda` conservan la suya. e2e o
      Chromium: `getComputedStyle` de un enlace de la barra enfocado con
      teclado da `outline-width: 2px`.
- [ ] Contraste del contorno contra el fondo de la pagina y de `.panel` de
      3:1 o mas (WCAG 1.4.11), medido por QA.
- [ ] Sin cambios en el foco con mouse (`:focus-visible`, no `:focus`) y
      consola limpia en el e2e.

## Fuera de alcance

- Reordenar o colapsar la barra de navegacion (ficha 155).
- Atajos de teclado nuevos.

## Para el humano

(nada)
