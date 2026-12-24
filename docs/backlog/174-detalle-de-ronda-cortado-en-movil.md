# 174. El detalle de la ronda se corta en el telefono

estado: aprobado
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

## Notas del PO

- Repro en dev 2290460f con `seed_demo`, Chromium, `/partidas/27`: a 375 px `.resumen` termina en x = 473 y el panel en 363, con
  `overflow: hidden` (111 px ocultos); a 430 px se ocultan 56. A 600 px entra.
- Causa probable: `@media (max-width: 900px) { .round-detail { grid-template-columns: 1fr } }`. `1fr` no baja del minimo de su
  contenido, y la tabla de jugadores lo lleva a 444 px. `minmax(0, 1fr)` lo dejaria achicarse; lo confirma el Arquitecto.

## Diseno

(arquitecto 20261223T2331Z-r6it30, sobre dev ac5dd981) Implementar despues de que #168 y #170 se mergeen: las dos tocan `styles.css`.
Filtros duros: pasa. Una linea de CSS y su e2e, sin numeros nuevos: ni `metricas.md`, ni migracion, ni `recompute`.

**Causa confirmada** en Chromium con `seed_demo`, `/partidas/27#ronda-1`: `1fr` es `minmax(auto, 1fr)`, asi que la columna no baja del ancho
minimo de la tabla «Jugadores de la ronda» (444 px). Como la columna crece con ella, `.table-wrap` nunca desborda por dentro: por eso
tampoco se vuelve la region desplazable con teclado de la ficha 152, y el panel corta todo.

| ancho | `.resumen` y feed, contra el borde interior del panel | caja de la tabla |
|---|---|---|
| 320 / 375 / 430 hoy | 181 / 126 / 71 px afuera | 444 de 444, sin scroll |
| 320 / 375 / 430 con el cambio | adentro | 444 en 262 / 317 / 372, `role="region"` y `tabindex="0"` |
| 600 a 1280 | igual que hoy | igual que hoy |

**Cambio:** `frontend/src/styles.css`, la regla de 900 px: `.round-detail { grid-template-columns: minmax(0, 1fr); }`, con un comentario que diga
por que (la tabla se desplaza sola; con `1fr` empuja la columna). **No tocar** la regla de dos columnas: entre 901 y 920 px la primera
columna se angosta un poco para que la tabla entre entera, y con `minmax(0, 1fr)` ahi la tabla pasaria a desplazarse 17 px sin necesidad.
Tampoco `overflow` del panel ni `min-width: 0` en los hijos: arreglan lo mismo con mas reglas.

**Test:** `frontend/e2e/detalle-ronda-movil.spec.js` (nuevo; `humo.spec.js` lo tocan todas las ramas), con `vigilarConsola`:
- `el detalle de la ronda entra en el telefono`: a 375 y 430 px, el borde derecho de `.resumen`, de la linea de sitio (`.round-detail .note`) y de
  `.timeline` no pasa el borde interior de `#rondas` (borde del panel menos su `padding-right`). Hoy falla con 126 y 71 px.
- En el mismo, la tabla: una `region` con nombre que contiene «Jugadores de la ronda», `scrollWidth > clientWidth`, y tras enfocarla `ArrowRight` sube
  su `scrollLeft` y **no** cambia la pestaña activa (la flecha tambien pasa de ronda; `navegacionRondas.js` ya lo exceptua en `.table-wrap`).
- `a 1280 px sigue en dos columnas`: los dos hijos de `.round-detail` tienen el mismo `top` y distinto `left`.

**Orden:** e2e en rojo -> la linea -> suite entera.

**Puede romperse:** `tablas-con-teclado.spec.js`, que recorre tablas anchas: a 375 px esta pasa a ser una mas con foco. El ancla `#ronda-N` no cambia.

**Verificacion manual:** `/partidas/27#ronda-1` a 375 px: el resumen se lee entero y la tabla se desplaza con el dedo.

Skills: no aplica (CSS de una regla, con la causa medida).
Skills del repo: testing-strategy (es geometria: solo e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0026Z-r6it35, sobre dev b17f188d, con la 168 y la 170) El diseno completo: una linea en `styles.css` y `e2e/detalle-ronda-movil.spec.js`. Sin
desvios: la regla de dos columnas no se toca.

**Criterio -> test:**
- Resumen, sitio y feed adentro, y la tabla con su propio desplazamiento, tambien con teclado: «a 375 px…» y «a 430 px el detalle de la ronda entra y solo la
  tabla se desplaza».
- 1280 px como hoy: «a 1280 px el detalle de la ronda sigue en dos columnas».

**Rojo antes del arreglo:** los dos primeros caen en la medida del borde (121 px afuera a 375, 66 a 430, en la ultima partida de `seed_demo`); el de 1280 pasa antes y despues, porque fija lo de hoy.

**Mirado en Chromium** en todas las rondas de tres partidas de `seed_demo`: a 320, 375, 430, 600, 768, 900, 901, 920 y 1280 px nada de `#rondas` pasa el borde
interior del panel. La tabla se desplaza solo a 320, 375 y 430 (444 px en 262, 317 y 372). La barra de recorrido de la 168 tambien entra.

`verificar.sh`: VERDE 8a80eb7e6 (1686 tests backend, 634 vitest, 210 e2e). Despues solo cambio esta ficha.

Skills: ninguna de afuera.
Skills del repo: test-driven-development (rojo, arriba), modern-web-guidance (buscada; la guia `css-layout` recomienda `fr` y
`minmax`, sin tratar este caso), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-24 sobre 4d9f8bdf (revisor 20261224T0103Z-r6it37), con dev e5d8a1bd adentro. A ciegas primero, despues la ficha.

Sin hallazgos. Veredicto: aprobar.

- Medido aparte en Chromium con `seed_demo`, el build de la rama y la regla vieja inyectada encima, cuanto se pasan del panel `.resumen`, la nota y el feed:
  a 320, 375 y 430 px, 176, 121 y 66 px antes y nada ahora. De 600 a 1280 px (con 900 y 901, los dos lados del corte) las columnas miden lo mismo que antes.
- A 375 px, 261 mediciones recorriendo las pestañas de ronda de las 29 partidas del seed: nunca se pasa. La pagina no se desplaza de costado en ningun ancho.
- El e2e nuevo prueba lo que dice: mide el borde derecho en los dos anchos (con la regla vieja daria 121 y 66), que la tabla se desplaza con el teclado
  sin cambiar de ronda, y las dos columnas a 1280 px.
- Criterios: los tres cubiertos. El diff no sale de `archivos:` y no hay numeros nuevos.
- `verificar.sh`: VERDE 4d9f8bdf5 (1692 tests backend, 634 vitest, 210 e2e). Despues solo cambio esta ficha.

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
