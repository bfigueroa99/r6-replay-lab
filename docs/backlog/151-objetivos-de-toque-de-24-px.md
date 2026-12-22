# 151. Enlaces y botones de orden de 24 px o mas

estado: entregado
candado: -
rama: claude/equipo-dev/151-objetivos-de-toque-de-24-px
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#148 (estudio de UX R6-2, WCAG 2.5.8)
archivos: frontend/src/styles.css, frontend/e2e/objetivos-de-toque.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0207Z-ciYoKui, dev 20261222T1303Z-cXWXyNq, revisor 20261222T1331Z-ci46UgC, qa 20261222T1532Z-cHyZVjP, release 20261222T1532Z-cHyZVjP

## PR

**[equipo-dev][frontend] Enlaces y botones de orden de 24 px o mas**

### Que cambia

Los nombres y mapas de las tablas, los enlaces del stack rival, el chip del jugador y los botones de orden de columna miden ahora al menos 24 px de alto (y los de orden, 24 de ancho): se tocan sin errar en pantallas tactiles y con puntero impreciso. La letra y las columnas no cambian; las filas con enlace crecen de ~37 a ~40 px.

### Por que esto y no otra cosa

Ficha 151, del estudio de UX (R6-2; WCAG 2.5.8). Refs bfigueroa99/r6-replay-lab#148. Se agranda el area que se toca con `inline-flex` y `min-height`, no la letra ni el padding: la fila crece solo lo que falta y el texto no cambia de linea base. Redisenar tablas o barra queda para la ficha 155.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE f801f1465, 1472 tests backend, 493 vitest, 141 e2e (QA; se repite sobre el commit de entrega).
- Test nuevo (e2e, `objetivos-de-toque.spec.js`, 6): en `/`, `/partidas` y el detalle, a 1280 y 390 px, ningun `a` ni `button` visible fuera de un `p` bajo 24 px de alto ni `.th-orden` bajo 24 de ancho; `EXCEPCIONES` vacia.
- QA en Chromium: 12 rutas a dos anchos con base sembrada y 10 con base vacia, 0 objetivos chicos, 0 enlaces recortados, consola limpia; teclado y contraste (14,17:1) sin cambios; mutaciones: sin la regla de `td a` o la de `a.chip`, 6 en rojo.
- OMC: diseno `plan=— · revisión=— · verificación=—`; implementacion `plan=— · revisión=3 LOW (2 arreglados) · verificación=—`; revision `plan=— · revisión=0 hallazgos · verificación=—`; QA `plan=— · revisión=— · verificación=PASS`.
- Skills del repo: accessibility-review, testing-strategy, test-driven-development, verification-before-completion.

### Riesgos y lo que no entra

Solo CSS y un e2e: sin migracion, backend ni recompute. Chunk JS inicial igual (201644 B); CSS +132 B (+0,9 %). Queda 1 LOW: el e2e mide solo las tres paginas del criterio (la QA midio las 12). El `min-height` de `.th-orden` hoy es redundante (su padding ya da 24 px); queda como resguardo.

### Como probarlo en 2 minutos

1. `cd frontend; npm run build`, luego `cd ../backend; python manage.py runserver`.
2. En las herramientas del navegador, 390 px de ancho: en Partidas y en el detalle de una partida, los nombres y mapas tienen 24 px de alto (inspeccionar un `td a`) y las tablas se ven igual de densas.
3. `cd frontend; npx playwright test e2e/objetivos-de-toque.spec.js`: 6 en verde.

### Verificar en el PC

A 390 px, Partidas y el detalle de una partida: los nombres y mapas se tocan sin errar.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno. Una idea a `ALCANCE.md`: `/tendencias` desborda a 390 px (WCAG 1.4.10), igual en dev.

## Que gana quien usa la app

Los enlaces de nombres y de mapas (16 a 17 px de alto), el chip del jugador
(23 px) y los botones de orden de columna (23x29 px) se pueden tocar sin
errar en pantallas tactiles y con puntero impreciso.

## Criterios de aceptacion

- [x] Los enlaces dentro de tablas (`td a`) y el chip del jugador tienen un
      area de toque de al menos 24 px de alto (padding vertical o
      `min-height`, sin cambiar el alto de fila mas de lo necesario).
- [x] `.th-orden` mide al menos 24x24 px.
- [x] e2e o script de Chromium en 1280 px y en 390 px de ancho sobre
      `seed_demo`: en Resumen, Partidas y el detalle de una partida ningun
      `a` ni `button` visible mide menos de 24 px de alto, salvo los que
      WCAG 2.5.8 exceptua (en linea dentro de un parrafo); la lista de los
      que quedan va en la ficha (vacia).
- [x] Las tablas no cambian de columnas ni de datos: los e2e existentes
      siguen verdes sin tocar sus numeros.

## Fuera de alcance

- Rediseño de las tablas o de la barra (ficha 155).

## Diseno

(arquitecto 20261222T0207Z-ciYoKui, sobre dev c6a94dd; el detalle, en `git log` de esta rama)
WCAG 2.5.8: se agranda el area, no la letra; excepcion del enlace en linea en un `p`. `td a` con
`inline-flex` y `min-height: 24px`; `.th-orden` con `min-height` y `min-width` de 24; `a.chip` con
`min-height: 24px`. e2e a 1280 y 390 px en tres rutas con `EXCEPCIONES` en el propio test.

Skills del repo: accessibility-review, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1303Z-cXWXyNq, sobre dev b2c6660) El diseno completo, mas `.stacks-rivales a` en la regla
de `td a` (nicks y «Ver en Duelos» del stack rival, 16 px). Rojo visto antes del codigo (6 failed). La
lista de los que quedan bajo 24 px es vacia. Revision ciega: 3 LOW, 2 arreglados. VERDE 6f56ec007
(1472, 493, 141).

Skills del repo: accessibility-review, testing-strategy, test-driven-development, verification-before-completion.
OMC: plan=— · revisión=3 LOW (2 arreglados) · verificación=—

## Revision 2026-12-22 sobre f13ae35a

(revisor 20261222T1331Z-ci46UgC) Aprobar -> `revisado`, sin hallazgos nuevos. Queda el LOW del Dev (el
e2e recorre solo las tres paginas del criterio). VERDE f13ae35a9 (1472, 493, 141).

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos · verificación=—

## QA 2026-12-22 sobre f801f146

(qa 20261222T1532Z-cHyZVjP) Veredicto: `aprobado`.

- `check.sh`: VERDE f801f1465 en 278s (1472 tests backend, 493 vitest, 141 e2e).
- Chromium (Playwright, scratchpad) sobre `seed_demo`, 12 rutas (`/`, `/coach`, `/operadores`,
  `/companeros`, `/duelos`, `/tendencias`, `/partidas`, el detalle, `/datos`, `/ajustes`, `/ruleta`,
  `/jugadores/1`) a 1280 y 390 px: 0 objetivos bajo 24 px, 0 `td a` recortados, consola limpia; filas
  38-41 px a 1280 y 34-37 a 390. Base vacia (10 rutas): igual. Teclado: Tab 29 llega al primer enlace
  de `/partidas`, contorno 2px, 24 px de alto. Contraste de `td a`: 14,17:1.
- `curl` borde (`page=-1`, `until=foo`, `side=`): 200 (sin backend en la ficha).
- Chunk JS inicial 201644 B, igual que dev; CSS 15330 -> 15462 B (+0,9 %).
- Mutaciones: sin `td a` -> 6 rojo; sin `a.chip` -> 6 rojo; sin `min-height` de `.th-orden` -> verde
  (redundante con su padding).
- Previo a la ficha, a `ALCANCE.md`: `/tendencias` desborda a 390 px (WCAG 1.4.10), igual en dev.

Skills del repo: accessibility-review (2.5.8 en 12 rutas; 0 Critical, 0 Major), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
