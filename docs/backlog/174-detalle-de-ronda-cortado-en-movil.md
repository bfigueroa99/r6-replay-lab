# 174. El detalle de la ronda se corta en el telefono

estado: entregado (PR pendiente de merge: #191, la sesion no tuvo permiso para fusionar)
candado: -
rama: claude/equipo-dev/174-detalle-de-ronda-cortado-en-movil
tipo: bug
epica: -
area: frontend
prioridad: 2
fuente: visto por el dev de la 168 (sesion 20261223T2257Z-r6it28)
archivos: frontend/src/styles.css, frontend/e2e/detalle-ronda-movil.spec.js
turnos: po 20261223T2257Z-r6it28, arquitecto 20261223T2331Z-r6it30, dev 20261224T0026Z-r6it35, revisor 20261224T0103Z-r6it37, qa 20261224T0210Z-r6it43, release 20261224T0210Z-r6it43

## PR

`[equipo-dev][frontend] El detalle de la ronda entra entero en el teléfono`. Una linea de CSS y su e2e; sin migracion, `recompute` ni dependencias. Como probarlo:
abrir una partida con la ventana a 375 px y leer el resumen y el feed de una ronda. La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

En una ventana angosta se puede leer entero el resumen de la ronda, el feed y la condicion. Hoy el texto se corta contra el borde
derecho del panel y no hay forma de desplazarlo: a 375 px se pierden 111 px de cada linea.

## Criterios de aceptacion

- [x] A 375 y a 430 px, `.resumen`, la linea de sitio y el feed de `#rondas` terminan dentro del panel. e2e que mide el borde derecho y
      falla hoy.
- [x] La tabla «Jugadores de la ronda» se sigue desplazando dentro de su propio contenedor, tambien con el teclado.
- [x] A 1280 px el detalle se ve igual que hoy (dos columnas).

## Fuera de alcance

- Otras paginas y otras tablas anchas (ideas T26 y T35).

## Diseno

(arquitecto 20261223T2331Z-r6it30) El detalle, en `git log`. `1fr` es `minmax(auto, 1fr)`: la columna no baja del ancho minimo de la tabla «Jugadores de la
ronda» y el panel, con `overflow: hidden`, corta todo; la tabla nunca desborda por dentro y por eso tampoco se desplazaba. Se cambia solo la regla de 900 px a
`minmax(0, 1fr)`; la de dos columnas no se toca.

Skills: no aplica. Skills del repo: testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0026Z-r6it35) Como el diseno: una linea en `styles.css` y `e2e/detalle-ronda-movil.spec.js`, con los dos casos del telefono vistos en rojo antes
(121 px afuera a 375, 66 a 430) y el de 1280 px, que fija lo de siempre.

Skills: ninguna de afuera. Skills del repo: test-driven-development, modern-web-guidance, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-24 sobre 4d9f8bdf (revisor 20261224T0103Z-r6it37). Aprobar, sin hallazgos. 261 mediciones a 375 px sobre las 29 partidas del seed: nada se pasa.

Skills del repo: verification-before-completion. De turno, accessibility (skillsf99): reflujo a 320 px (WCAG 1.4.10).
OMC: plan=— · revisión=0 hallazgos (pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA

2026-12-24 sobre 6af84056 (qa 20261224T0210Z-r6it43), con la 161 de dev adentro. Veredicto: aprobado.

Chromium sobre el build de la rama y `seed_demo`, mas dos partidas armadas para romperlo: nicks de 15 letras anchas, sitio de tres salas, una ronda sin feed y una
partida de un solo jugador. Se mide cuanto pasa del borde interior de `#rondas` lo que mas se pasa, fuera de la tabla, con la regla nueva y con la vieja inyectada.

| ancho | regla vieja | regla nueva | tabla |
|---|---|---|---|
| 320 / 375 / 430 | 172 a 434 / 117 a 379 / 62 a 324 px afuera | 0 en las seis rondas | se desplaza sola, `region` con foco |
| 600 | hasta 154 px con los nicks anchos | 0 | se desplaza sola solo si no entra |
| 900 y 1280 | 0 | 0 | entra entera, igual que antes |

- Teclado a 320 px: Tab llega a «Tabla: Rondas, Jugadores de la ronda», contorno de 2 px, la flecha llega hasta el final (435 de 435) y la ronda sigue en R1.
- Accesibilidad (WCAG 1.4.10 y 2.1.1 en lo que cambia): Critical 0, Major 0. Contraste minimo del detalle 4,61:1. La pagina no se corre de costado; consola limpia.
- Mutaciones: una sola columna siempre tira «a 1280 px…»; `.table-wrap` con `overflow-x: hidden` tira los dos del telefono y dos de `tablas-con-teclado`.
- Base vacia: `/`, `/partidas/1`, `/api/matches/`, `?page=-1` en 200 y `/api/matches/1/` en 404. Sembrada: `?until=foo`, `?map=` en 200; sin trazas.
- El chunk inicial no crece: el cambio es de CSS.
- **Fuera de esta ficha:** de 901 a unos 935 px, ya en dos columnas, la tabla se corta hasta 34 px si los nicks son largos. En dev pasa igual. Va a `ALCANCE.md` (T50).
- `verificar.sh`: VERDE 6af84056f (1711 tests backend, 640 vitest, 214 e2e).

Skills del repo: accessibility-review (arriba), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
