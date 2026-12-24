# 174. El detalle de la ronda se corta en el telefono

estado: propuesto
candado: arquitecto 2026-12-24T00:23Z
rama: -
tipo: bug
epica: -
area: frontend
prioridad: 2
fuente: visto por el dev de la 168 (sesion 20261223T2257Z-r6it28)
archivos: frontend/src/styles.css, frontend/e2e/humo.spec.js
turnos: po 20261223T2257Z-r6it28

## PR

## Que gana quien usa la app

En una ventana angosta se puede leer entero el resumen de la ronda, el feed y la condicion. Hoy el texto se corta contra el borde
derecho del panel y no hay forma de desplazarlo: a 375 px se pierden 111 px de cada linea.

## Criterios de aceptacion

- [ ] A 375 y a 430 px, `.resumen`, la linea de sitio y el feed de `#rondas` terminan dentro del panel. e2e que mide el borde derecho y
      falla hoy.
- [ ] La tabla «Jugadores de la ronda» se sigue desplazando dentro de su propio contenedor, tambien con el teclado.
- [ ] A 1280 px el detalle se ve igual que hoy (dos columnas).

## Fuera de alcance

- Otras paginas y otras tablas anchas (ideas T26 y T35).

## Notas del PO

- Repro en dev 2290460f con `seed_demo`, Chromium, `/partidas/27`: a 375 px `.resumen` termina en x = 473 y el panel en 363, con
  `overflow: hidden` (111 px ocultos); a 430 px se ocultan 56. A 600 px entra.
- Causa probable: `@media (max-width: 900px) { .round-detail { grid-template-columns: 1fr } }`. `1fr` no baja del minimo de su
  contenido, y la tabla de jugadores lo lleva a 444 px. `minmax(0, 1fr)` lo dejaria achicarse; lo confirma el Arquitecto.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
