# 151. Enlaces y botones de orden de 24 px o mas

estado: en curso 2026-12-22
candado: dev 2026-12-22 13:04
rama: claude/equipo-dev/151-objetivos-de-toque-de-24-px
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#148 (estudio de UX R6-2, WCAG 2.5.8)
archivos: frontend/src/styles.css, frontend/e2e/objetivos-de-toque.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0207Z-ciYoKui, dev 20261222T1303Z-cXWXyNq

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

## Para el humano

(nada)
