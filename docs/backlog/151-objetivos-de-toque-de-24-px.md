# 151. Enlaces y botones de orden de 24 px o mas

estado: aprobado
candado: release 2026-12-22T15:45Z
rama: claude/equipo-dev/151-objetivos-de-toque-de-24-px
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#148 (estudio de UX R6-2, WCAG 2.5.8)
archivos: frontend/src/styles.css, frontend/e2e/objetivos-de-toque.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0207Z-ciYoKui, dev 20261222T1303Z-cXWXyNq, revisor 20261222T1331Z-ci46UgC, qa 20261222T1532Z-cHyZVjP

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

## Diseno

(arquitecto 20261222T0207Z-ciYoKui, sobre dev c6a94dd) Filtros duros: pasa (solo CSS y un e2e; sin
red, dependencias, POST ni migracion). Una forma obvia: sin consenso ni arena.

**Implementar despues de que #140 se mergee**: comparte `frontend/src/styles.css` con la rama de la
140 (`revisado`). Choque de contexto, no de logica. La 150 y la 152 tambien tocan `styles.css`, en
reglas distintas: el que llegue segundo mergea dev antes de empezar.

**Regla (WCAG 2.5.8, objetivo minimo 24x24 CSS px):** se agranda el area que se toca, no la letra.
Excepcion que se usa: el enlace en linea dentro de un parrafo (`p a`), como dice la norma.

**Archivos y por que:**

- `frontend/src/styles.css`:
  - `td a { display: inline-flex; align-items: center; min-height: 24px; }`: los nombres y mapas de
    las tablas (hoy 16-17 px). `inline-flex` y no `padding` vertical: el alto de fila no crece mas que
    lo que falta para 24 (la celda ya tiene su padding), y el texto no se mueve de linea base visible.
  - `.th-orden { min-height: 24px; min-width: 24px; }` junto a su regla (linea ~297): hoy 23x29 en las
    columnas angostas a 390 px (`@media` de la linea ~500 baja el padding a `6px 7px`).
  - `a.chip { min-height: 24px; }`: el chip del jugador de la topbar (`App.jsx:186`, 23 px). Solo
    `a.chip`: los `span.chip` no se tocan y no son objetivos.
- `frontend/e2e/objetivos-de-toque.spec.js` (nuevo; `vigilarConsola`): para cada ancho (1280 y 390
  px, `page.setViewportSize`) y cada ruta (`/`, `/partidas`, `/partidas/<id>` con el id de
  `/api/matches/?limit=1`), `page.locator('a:visible, button:visible').evaluateAll` devuelve los que
  miden menos de 24 px de alto (`getBoundingClientRect().height < 24`), sin los que estan dentro de
  un `p` (`el.closest('p')`). El test afirma esa lista contra una constante `EXCEPCIONES` del propio
  archivo (selector + motivo), que arranca vacia; si al medir aparece algo fuera de `td a`,
  `.th-orden` y `a.chip`, el Dev lo arregla si es una regla de una linea y, si no, lo suma a
  `EXCEPCIONES` con el motivo y lo anota en `## Implementacion` (es "la lista de los que quedan" del
  criterio 3). Consola limpia.

**Tests:** el e2e nuevo. Los e2e existentes no tocan numeros (criterio 4): `check.sh` completo lo
prueba.

**Orden:** e2e en rojo (hoy da `td a` de 16-17 px) -> las tres reglas -> e2e verde -> `check.sh`.

**Puede romperse:** filas un poco mas altas en tablas largas (Partidas, Duelos): es lo que pide el
criterio; si alguna tabla pasa a desbordar en 390 px, lo cubre la 152. Un e2e que mida alturas
exactas de fila (`git grep "boundingBox" frontend/e2e`): revisarlo antes. El `inline-flex` en `td a`
cambia como corta un nombre largo: si una celda con `white-space: nowrap` heredado se ve cortada en
390 px, usar `display: inline-block; padding-block: 4px` en su lugar y anotarlo.

**Verificacion manual:** en el PC (o 390 px en las herramientas del navegador), Partidas y el detalle
de una partida: los nombres y mapas se tocan sin errar y las tablas se ven igual de densas.

Skills: no aplica (CSS del repo).
Skills del repo: accessibility-review (WCAG 2.5.8 con su excepcion en linea), testing-strategy (medida en e2e a dos anchos, excepciones con motivo en el propio test).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1303Z-cXWXyNq, sobre dev b2c6660, que ya trae la 140 y la 150)

Quedo el diseno completo, mas una regla:

- `styles.css`: `td a` con `display: inline-flex; align-items: center; min-height: 24px` (nombres, mapas, fechas y rondas de las tablas: 16-17 px -> 24); `.th-orden` con `min-height` y `min-width` de 24 px; `a.chip { min-height: 24px }` (el chip del jugador de la topbar, 23 px). Los `span.chip` no cambian.
- Desvio: `.stacks-rivales a` entra en la misma regla que `td a`. Al medir salieron los nicks y «Ver en Duelos» del stack rival del detalle (16 px, en un `div`, no en un `p`): es una regla de una linea, asi que se arreglo en vez de exceptuarse (lo pide el diseno).
- `e2e/objetivos-de-toque.spec.js` (nuevo, 6: `/`, `/partidas` y el detalle, a 1280 y 390 px, consola limpia): lista los `a` y `button` visibles fuera de un `p` con menos de 24 px de alto, y los `.th-orden` con menos de 24 de ancho; afirma que esa lista es `EXCEPCIONES`, que queda vacia: **no queda ningun objetivo bajo 24 px en esas tres paginas** (la lista del criterio 3). Las excepciones se comparan por selector y texto exactos.

Test que falla primero: el e2e sobre dev dio 6 en rojo (116 `td a`, 6 `a.chip` y 8 enlaces del stack rival bajo 24 px); con las reglas, 6 en verde. Mutacion: sin el `min-width` de `.th-orden`, cae el detalle a 390 px.

Criterio 4: `check.sh` completo en verde sin tocar ningun numero de los e2e existentes. Las filas con enlace pasan de ~37 a ~40 px de alto (lo que falta para 24, como pide el criterio 1).

Revision ciega (eje de estandares, `revision.md`, subagente con el archivo de `omc-code-reviewer`; reviso las 20 columnas con `<Link>` y ninguna se rompe con `inline-flex`): aprobar, 3 LOW; arreglados 2 (el e2e no medía el ancho de `.th-orden`; `EXCEPCIONES` comparaba por subcadena). Queda 1: el e2e recorre solo las tres paginas del criterio 3, aunque la regla vale para todas.

Verificacion: `verificar.sh` VERDE 6f56ec007 en 209s (1472 tests backend, 493 vitest, 141 e2e).

Verificar en el PC: a 390 px (herramientas del navegador), Partidas y el detalle de una partida: los nombres y mapas se tocan sin errar y las tablas se ven igual de densas.

Skills: no aplica (CSS del repo). `modern-web-guidance` no se leyo en este turno (P9: se siguio con el diseno y WCAG 2.5.8).
Skills del repo: accessibility-review (WCAG 2.5.8 con su excepcion en linea), testing-strategy (medida a dos anchos con excepciones en el propio test), test-driven-development (rojo visto en el e2e y mutacion), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=3 LOW (2 arreglados) · verificación=—

## Revision 2026-12-22 sobre f13ae35a

(revisor 20261222T1331Z-ci46UgC, turno de la rotacion de loops, relevo de chatgpt-glock)

Revision a ciegas (eje de estandares, prompt de `revision.md`, subagente general con el brief de `omc-code-reviewer`): sin hallazgos. Reviso los enlaces dentro de `td` y del stack rival en Matches, Duelos, MatchDetail, Teammates, Trends y VentajaTirada: los separadores quedan fuera del enlace, `Ronda {n}` queda en un solo item del flex y `.btn` le gana en especificidad a `td a`. `a.chip` ya era `inline-flex`; `.th-orden` convive con su `display: block; width: 100%`.

Confirmado por el lider:

- Criterio 1 y 2: las tres reglas de `styles.css` estan en el diff (`td a, .stacks-rivales a`, `a.chip`, `.th-orden` con `min-height` y `min-width`).
- Criterio 3: `e2e/objetivos-de-toque.spec.js` mide `/`, `/partidas` y el detalle a 1280 y 390 px, deja fuera solo lo que esta en un `p` y afirma `EXCEPCIONES` vacia por comparacion exacta. La lista de los que quedan es vacia y esta en `## Implementacion`.
- Criterio 4: ningun e2e existente cambio sus numeros (el diff no toca otros `e2e/`); `check.sh` completo en verde.
- `archivos:` cubre el diff; `.stacks-rivales a` esta explicado en Implementacion. Sin numeros nuevos (no aplica `metricas.md`), sin `console.log`, identificadores sin tildes.

Queda el LOW que anoto el Dev (el e2e recorre solo las tres paginas del criterio 3): no bloquea.

Verificacion: `verificar.sh` VERDE f13ae35a9 en 261s (1472 tests backend, 493 vitest, 141 e2e).

Veredicto: aprobar -> `revisado`.

Skills del repo: verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=0 hallazgos · verificación=—

## QA 2026-12-22 sobre f801f146

(qa 20261222T1532Z-cHyZVjP, turno de la rotacion de loops, relevo de chatgpt-glock)

- `check.sh` completo: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --` -> VERDE f801f1465 en 278s (1472 tests backend, 493 vitest, 141 e2e). Criterio 4: ningun e2e existente cambio sus numeros.
- Criterios 1 a 3, mas alla de las tres paginas: script de Chromium (Playwright, scratchpad) sobre `e2e/servidor.js` (`seed_demo`) en 12 rutas (`/`, `/coach`, `/operadores`, `/companeros`, `/duelos`, `/tendencias`, `/partidas`, el detalle, `/datos`, `/ajustes`, `/ruleta`, `/jugadores/1`), a 1280 y 390 px: 0 `a` ni `button` visibles fuera de un `p` bajo 24 px de alto, 0 `.th-orden` bajo 24 de ancho, 0 `td a` recortados, consola limpia. Filas: 38-41 px a 1280 y 34-37 a 390 (`/partidas`, 41 y 37). Base vacia (`migrate` sin seed, 10 rutas): 0 objetivos chicos, consola limpia.
- Teclado: en `/partidas` el Tab 29 llega al primer enlace de tabla, con contorno `solid 2px` y 24 px de alto.
- Contraste: el texto de `td a` (`rgb(230,237,243)`) da 14.17:1 sobre el panel; la ficha no cambia colores.
- `curl` con parametros borde (`/api/matches/?limit=1&page=-1`, `?until=foo`, `/api/overview/?side=`, `/partidas`): 200. La ficha no toca el backend.
- Build: el chunk JS inicial pesa lo mismo que en dev (201644 B, 0 %); el CSS pasa de 15330 a 15462 B (+0,9 %).
- Mutacion (`vite build` + `playwright test e2e/objetivos-de-toque.spec.js`): sin la regla `td a, .stacks-rivales a`, 6 en rojo; sin `a.chip { min-height }`, 6 en rojo; sin el `min-height` de `.th-orden`, 6 en verde: el padding ya les da 24 px de alto (es redundante, no dana; el `min-width` lo probo la mutacion del Dev).
- Lo que ya estaba (va a `ALCANCE.md`): `/tendencias` desborda a 390 px (`scrollWidth` 843), igual en dev (WCAG 1.4.10, Reflow).
- OMC receta 3 (`omc-verifier`, subagente general con su archivo): PASS, los 4 criterios VERIFIED.

Veredicto: `aprobado`.

Skills del repo: accessibility-review (WCAG 2.5.8 en 12 rutas a dos anchos, teclado y contraste medidos; 0 Critical, 0 Major; 1 hallazgo previo a la ficha a ALCANCE), verification-before-completion (verde y medidas a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
