# 156. Glosario de metricas

estado: entregado
candado: -
rama: claude/equipo-dev/156-glosario-de-metricas
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-7, WCAG 3.1.3)
archivos: frontend/src/glosario.js, frontend/src/glosario.test.js, frontend/src/pages/Glosario.jsx, frontend/src/App.jsx, frontend/src/titulo.js, frontend/src/titulo.test.js, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Ajustes.jsx, frontend/e2e/glosario.spec.js, frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css, README.md
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T1125Z-cS1oMMZ, dev 20261222T1227Z-cV7Yoww, revisor 20261222T1245Z-cXWXyNq, dev 20261222T1532Z-cHyZVjP, revisor 20261222T1934Z-cDJa3LC, qa 20261222T1954Z-vgn395c, release 20261222T1954Z-vgn395c

## PR

**[equipo-dev][frontend] Glosario de métricas**

### Que cambia

Una pagina nueva, `/glosario`, explica en una linea cada termino de juego que la app usa sin decir que es: KST, duelo de apertura, entry kill, muerte tradeada y sin trade, apertura ganada devuelta y perdida vengada, y 1vX. Las tarjetas «Duelos de apertura», «KST» y «Muertes sin trade» del Inicio y del detalle de partida, y el panel «Aperturas que pesan», llevan un «¿Qué es?» que abre el glosario con el termino enfocado; Ajustes lo enlaza en un panel «Ayuda».

### Por que esto y no otra cosa

Ficha 156, del estudio de UX (R6-7; WCAG 3.1.3). Refs bfigueroa99/r6-replay-lab#151. Cada definicion sale de su fila de `docs/metricas.md` (un vitest compara el nombre de la fila con ese archivo), asi el glosario no inventa nada. Se descartaron los tooltips flotantes en cada numero (fuera de alcance de la ficha): un enlace por tarjeta llega por teclado y lector de pantalla sin componente nuevo.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (ver el comentario del merge); la QA dio VERDE 033a7cd6b, 1472 tests backend, 514 vitest, 158 e2e.
- Tests nuevos: vitest de `glosario.js` (8 terminos en orden, una linea de 160 o menos, ids de ancla unicos, `fila` presente en `metricas.md`, `entradaDe`) y del titulo «Glosario»; e2e `glosario.spec.js` (7: la pagina con `h1`, 8 `dt`/`dd` y titulo; «Qué es KST» lleva a `#kst` enfocado y en pantalla; apertura y sin trade; el panel Aperturas que pesan; las `Mini` del detalle; Ajustes; un ancla mal codificada no rompe la pagina).
- QA en Chromium con base vacia y sembrada: contraste minimo 5.21, enlaces de 52x24 px, nombre accesible que contiene el texto visible, Tab y Enter llegan al termino con foco visible, consola limpia, sin scroll horizontal a 320 px; chunk JS inicial +0,2 %; mutaciones 4 de 4.
- OMC: diseno `plan=— · revisión=— · verificación=—`; implementacion `plan=— · revisión=1 MEDIUM y 2 LOW (3 arreglados) · verificación=—`; primera revision `plan=— · revisión=1 HIGH, 1 MEDIUM y 5 LOW (0 arreglados, confirmados) · verificación=—`; arreglo `plan=— · revisión=2 LOW (1 arreglado) · verificación=—`; segunda revision `plan=— · revisión=1 MEDIUM y 1 LOW (0 arreglados, confirmados) · verificación=—`; QA `plan=— · revisión=— · verificación=PASS (pasada propia)`.
- Skills del repo: ux-copy, accessibility-review, testing-strategy, test-driven-development, design-critique, omc, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend: sin migracion, backend, recompute ni numeros nuevos (`metricas.md` no cambia). `styles.css` suma `a.note` (subrayado, 24 px) y `dl dt`/`dl dd`; no hay otro `a.note` ni otro `dl` en la app. Queda afuera, como idea T14 de `ALCANCE.md`: la tarjeta «Aperturas» del perfil de un jugador y un camino a Entry kill, Muerte tradeada y 1vX desde sus tablas. La nota de la pagina nombra `docs/metricas.md`, que quien usa la Release no tiene (decision del diseno).

### Como probarlo en 2 minutos

1. `cd frontend; npm run build`, luego `cd ../backend; python manage.py runserver`.
2. En el Inicio, «¿Qué es?» bajo KST: abre `/glosario#kst` con KST resaltado por el foco.
3. Ajustes, panel «Ayuda»: «Glosario de métricas».

### Verificar en el PC

Inicio y detalle de una partida: el «¿Qué es?» de las tarjetas y del panel Aperturas que pesan abre el glosario en su termino.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno (idea T14 en `ALCANCE.md`).

## Que gana quien usa la app

Quien no es del nicho entiende KST, trade, clutch, apertura, "ganada devuelta"
o "perdida vengada" sin salir de la app: una pagina breve de glosario y un
enlace desde las tarjetas que usan esos terminos.

## Criterios de aceptacion

- [ ] `glosario.js` con una definicion de una linea por termino, tomada de
      `docs/metricas.md` (sin inventar definiciones nuevas); vitest: cada
      termino tiene definicion y cada definicion no pasa de 160 caracteres.
- [ ] Pagina `/glosario` (ruta nueva, sin endpoint) con los terminos en una
      lista de definiciones (`dl`), enlazada desde Ajustes o el pie.
- [ ] Las tarjetas `Stat` y paneles que ya tienen `help` siguen igual; las
      que usan un termino del glosario sin `help` enlazan a su entrada
      (`/glosario#kst`).
- [ ] e2e: la pagina abre, tiene `h1`, y el enlace desde la tarjeta KST del
      inicio lleva a su definicion; consola limpia.

## Fuera de alcance

- Tooltips flotantes nuevos en cada numero (si el Arquitecto los prefiere,
  que lo anote y lo parta).

## Historia

- **Diseno** (arquitecto 20261222T1125Z-cS1oMMZ): `glosario.js` con 8 terminos `{ id, termino, definicion, fila }` sacados de `metricas.md`; pagina `Glosario.jsx` lazy con `dl` y foco al `#ancla`; ruta y titulo; «¿Qué es?» en las `Stat3` del Inicio; panel «Ayuda» en Ajustes; e2e. Sin tooltips.
- **Implementacion** (dev 20261222T1227Z-cV7Yoww): el diseno completo; desvio: el hash no se decodifica (un `#%E0` dejaba la pagina en blanco). TDD en vitest y en el e2e del ancla. VERDE 89e06aaf2.
- **Revision** (revisor 20261222T1245Z-cXWXyNq, sobre aa96de0): corregir. HIGH: «Aperturas que pesan» sin camino al glosario; MEDIUM: las `Mini` del detalle sin enlace; LOW: dos textos que se apartaban de su fila, un espacio de mas, «¿Qué es?» igual al texto gris.
- **Arreglo** (dev 20261222T1532Z-cHyZVjP): los cinco arreglados (enlace en el panel, prop `glosario` en `Mini`, textos de la fila, `a.note` subrayado y de 24 px por el e2e de la 151, `dl dt` en negrita). VERDE 75c87a83b.
- **Segunda revision** (revisor 20261222T1934Z-cDJa3LC, sobre db500a6): aprobar -> `revisado`. MEDIUM sin arreglar: la tarjeta «Aperturas» de `Jugador.jsx:166` no enlaza (no bloquea; idea T14). VERDE db500a6cd.
- **QA** (qa 20261222T1954Z-vgn395c, sobre 033a7cd): `aprobado`. VERDE 033a7cd6b (1472, 514, 158); `curl` a la SPA y a `/api/overview/` con parametros borde en base vacia y sembrada; accesibilidad en Chromium (contraste 5.21 minimo, 24 px, Tab y Enter al termino enfocado, consola limpia); chunk +0,2 %; mutaciones 4 de 4. Detalle en `git log` de la rama.

Verificar en el PC: Inicio y detalle de una partida: el «¿Qué es?» de las tarjetas y del panel Aperturas que pesan abre el glosario en su termino.

## Para el humano

(nada)
