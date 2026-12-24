# 177. Cuantos quedaban vivos en cada momento de la ronda

estado: propuesto
candado: arquitecto 2026-12-24 01:34 (20261224T0128Z-r6it39)
rama: -
tipo: funcionalidad
epica: revision-de-rondas
area: frontend
prioridad: 3
fuente: ALCANCE.md F13; `replica/features.csv`, «Como cambia la ventaja numerica dentro de la ronda» (should, partial)
archivos: frontend/src/lineaDeVivos.js, frontend/src/lineaDeVivos.test.js, frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css, frontend/e2e/linea-de-vivos.spec.js, docs/metricas.md
turnos: po 20261224T0123Z-r6it38

## PR

## Que gana quien usa la app

En el detalle de la ronda, una tira arriba del feed muestra la ronda de un vistazo: 5v5, 4v5, 4v4, 3v4, cada una con el segundo en que empezo. Se ve
cuando se dio vuelta sin leer el feed baja por baja ni contar vivos de memoria.

## Criterios de aceptacion

- [ ] La tira empieza con los jugadores de cada equipo en esa ronda (tu equipo primero) y suma un paso por cada salida: baja, muerte sin autor, teamkill o
      abandono. Un jugador sale una sola vez. Casos en vitest.
- [ ] Cada paso dice los vivos en texto («4v5») y el segundo jugado. El color (ventaja, parejo, desventaja) solo acompaña al texto.
- [ ] Una salida sin reloj, o de alguien que no figura en la ronda, no rompe la tira ni inventa un segundo. Casos en vitest.
- [ ] En una ronda sin bajas ni abandonos no hay tira. Una sin tu fila usa el equipo marcado como tuyo, como el feed.
- [ ] En las rondas con ventaja tirada, el mayor +N de la tira coincide con la marca de la pestaña (ficha 140), o el diseño dice en que casos no y la
      pagina no se contradice.
- [ ] A 375 px la pagina no se desplaza de costado y la tira se lee entera. e2e con la app real y consola limpia.

## Fuera de alcance

- Tocar un paso para ir a su baja en el feed (idea F36).
- Sumar la tira al texto de «Copiar ronda».
- La chance de ganar desde cada estado (idea K1) y rondas dadas vuelta en inferioridad (idea F12).

## Notas del PO

- Sin backend: `/api/matches/<id>/` ya trae por ronda `events` (con `kind`, `actor`, `target`, `clock`, `elapsed`, `order`) y `players` con `team_index`.
- Ya existen dos recorridos de vivos en el servidor con reglas finas: `ventaja_maxima` (`metrics.py`: junta las salidas del mismo segundo) y
  `_salidas` (`narrative.py`: quien se fue en la preparacion nunca jugo la accion). La tira tiene que decir lo mismo que esas dos frases en la misma pagina.
- En `seed_demo` tu muerte va con `order=0` antes de tus bajas aunque su reloj sea posterior (idea T7): el e2e no puede asumir relojes ordenados.
- La 174 (en cola) cambia el ancho del detalle de ronda en `styles.css`: disenar mirando su rama.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
