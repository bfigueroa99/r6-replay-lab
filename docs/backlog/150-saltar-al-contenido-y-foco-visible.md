# 150. Saltar al contenido y foco visible

estado: entregado
candado: -
rama: claude/equipo-dev/150-saltar-al-contenido-y-foco-visible
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#147 (estudio de UX R6-1, WCAG 2.4.1 y 2.4.7)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/accesibilidad.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0031Z-c9P6Dh3, dev 20261222T0302Z-c6mrFb2, revisor 20261222T1125Z-cS1oMMZ, qa 20261222T1203Z-cV7Yoww, release 20261222T1203Z-cV7Yoww

## PR

**[equipo-dev][frontend] Saltar al contenido y foco visible**

### Que cambia

Quien usa el teclado llega al contenido de cada pagina con un solo `Tab` y `Enter` («Saltar al contenido», que aparece al recibir foco), en vez de recorrer las 13 entradas de la barra. Y ve siempre donde esta el foco: un contorno naranja de 2 px en vez del de fabrica, que casi no se veia sobre el fondo oscuro. Con el mouse no cambia nada.

### Por que esto y no otra cosa

Ficha 150, del estudio de UX (R6-1; WCAG 2.4.1 y 2.4.7). Refs bfigueroa99/r6-replay-lab#147. El enlace no cambia la URL: dejar que el navegador ponga `#contenido` pisaria el `#ronda-N` del detalle de partida. Reordenar o colapsar la barra queda para la ficha 155.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE d5ff453f8, 1472 tests backend, 493 vitest, 135 e2e.
- Tests nuevos (e2e, `accesibilidad.spec.js`): «el primer tab enfoca saltar al contenido y lleva el foco al contenido», «saltar al contenido no pisa la ronda del detalle», «el foco de teclado se ve con un contorno de 2 px».
- QA en Chromium: 14 rutas con base sembrada y 3 con base vacia, contraste del contorno 6,51:1 o mas, `#ronda-2` intacto, movil y modo streamer; mutaciones 3 de 3.
- OMC: diseno `plan=— · revisión=— · verificación=—`; implementacion `plan=— · revisión=2 LOW (2 arreglados) · verificación=—`; revision `plan=— · revisión=2 LOW (0 arreglados, confirmados) · verificación=—`; QA `plan=— · revisión=— · verificación=PASS`.
- Skills del repo: modern-web-guidance, testing-strategy, accessibility-review, systematic-debugging, test-driven-development, omc, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend: sin migracion, backend ni recompute. Chunk inicial +204 B (0,10 %). Quedan 2 LOW del e2e sin tocar (fetch sin `?limit=1`, un comentario). La barra de navegacion no cambia (ficha 155).

### Como probarlo en 2 minutos

1. `cd frontend; npm run build`, luego `cd ../backend; python manage.py runserver`.
2. En cualquier pagina, `Tab`: arriba a la izquierda aparece «Saltar al contenido». `Enter` y `Tab`: el foco cae en el primer control de la pagina, con contorno naranja.
3. En `/partidas/<id>#ronda-2`, `Tab` y `Enter`: la URL sigue en `#ronda-2`.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Quien usa el teclado llega al contenido de cada pagina con un solo Tab en vez
de 13, y ve siempre donde esta el foco: hoy el contorno es el de fabrica del
navegador (auto, 1 px) y casi no se ve sobre el fondo oscuro.

## Criterios de aceptacion

- [x] El primer elemento enfocable de toda pagina es un enlace "Saltar al
      contenido", visible al recibir foco y oculto el resto del tiempo, que
      lleva el foco al contenedor principal (`<main id="contenido">` o el que
      ya exista, con `tabIndex={-1}`). e2e: primer Tab enfoca el enlace,
      Enter y el siguiente Tab cae dentro del contenido (no en la barra).
- [x] Regla global `:focus-visible` con contorno de 2 px en `--accent` y
      separacion de 2 px; `.th-orden` y `.rueda` conservan la suya. e2e o
      Chromium: `getComputedStyle` de un enlace de la barra enfocado con
      teclado da `outline-width: 2px`.
- [x] Contraste del contorno contra el fondo de la pagina y de `.panel` de
      3:1 o mas (WCAG 1.4.11), medido por QA.
- [x] Sin cambios en el foco con mouse (`:focus-visible`, no `:focus`) y
      consola limpia en el e2e.

## Fuera de alcance

- Reordenar o colapsar la barra de navegacion (ficha 155).
- Atajos de teclado nuevos.

## Diseno

(arquitecto 20261222T0031Z-c9P6Dh3, sobre dev 0e8d064; el detalle, en `git log` de esta rama)
Enlace «Saltar al contenido» como primer hijo de `.app`, con `onClick` que hace `preventDefault()` y
enfoca `<main id="contenido" tabIndex={-1}>`: **no cambia la URL**, para no pisar el `#ronda-N` que lee
el detalle de partida. `:focus-visible` global de 2 px en `--accent` con separacion de 2 px;
`.th-orden` y `.rueda` conservan la suya (mas especificas); `main:focus` sin contorno; oculto en modo
streamer. Tres e2e en `accesibilidad.spec.js`. Contraste del spike: 8,07 / 7,38 / 7,14 / 6,51 a 1.

Skills del repo: modern-web-guidance, testing-strategy, accessibility-review.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T0302Z-c6mrFb2, sobre dev e859cd0) El diseno completo. Desvios: el e2e del primer Tab
espera a que Tendencias pinte sus filtros (chunk diferido); el del detalle afirma ademas que la ronda
activa sigue en «R2». Rojo visto antes del codigo (3 failed). Revision ciega: 2 LOW, arreglados.
VERDE 700816ffe (1472, 485, 133).

Skills del repo: modern-web-guidance, systematic-debugging, test-driven-development, verification-before-completion.
OMC: plan=— · revisión=2 LOW (2 arreglados) · verificación=—

## Revision 2026-12-22 sobre 9f4e54d

(revisor 20261222T1125Z-cS1oMMZ) Aprobar -> `revisado`. VERDE 9f4e54d93 (1472, 493, 135). Revision
ciega de estandares: 2 LOW del e2e, confirmados y no bloqueantes (`/api/matches/` sin `?limit=1` en
`accesibilidad.spec.js:277`; el comentario de :288 promete mas de lo que prueba: lo que detecta el bug
es la URL).

Skills del repo: omc (receta 2), verification-before-completion.
OMC: plan=— · revisión=2 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre d5ff453

(qa 20261222T1203Z-cV7Yoww) Veredicto: `aprobado`. La rama ya trae `origin/dev` 95008a6.

- `check.sh`: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --` -> VERDE d5ff453f8 en
  291s (1472 tests backend, 493 vitest, 135 e2e).
- Chromium (Playwright, script en el scratchpad) contra `runserver` con base sembrada (`seed_demo`,
  29 partidas), en 14 rutas (`/`, `/coach`, `/operadores`, `/companeros`, `/duelos`, `/tendencias`,
  `/partidas`, `/partidas/29`, `/jugadores/1`, `/ruleta`, `/datos`, `/ajustes`, `/comparar/29`,
  `/no-existe`): primer `Tab` -> «Saltar al contenido» visible (top 8 px); `Enter` -> foco en
  `main#contenido`; `Tab` -> dentro de `main`, nunca en `header`, con `outline` 2px solid; URL sin
  cambio. Consola: 0 errores. Base vacia (`/`, `/partidas`, `/tendencias`): igual (cae en «Ajustes»).
- Contorno medido: rgb(255,138,61), 2px, separacion 2px. Contraste (WCAG 1.4.11): contra el fondo
  8,07:1, `.panel` 7,14:1, `--panel-2` 6,51:1, `--bg-soft` 7,38:1. Texto del enlace de salto: 7,99:1.
- Mouse: clic en un enlace de la barra -> `outlineStyle: none`. `/partidas/29#ronda-2`, `Tab`, `Enter`
  -> la URL sigue en `#ronda-2`. Movil 390 px: el enlace se ve en (12, 8), 154x37 px. Modo streamer:
  `.saltar` con `display: none`. `.th-orden` enfocada: 2px con separacion -2px (la suya); `.rueda`:
  sin contorno, con su brillo (la suya, sin cambios).
- Chunk inicial: 201440 -> 201644 B (+0,10 %); CSS 15027 -> 15330 B.
- Mutaciones (build + `npx playwright test e2e/accesibilidad.spec.js`): sin `preventDefault` -> caen 2;
  contorno de 1px -> cae «contorno de 2 px»; `:focus` en vez de `:focus-visible` -> cae el mismo. 3 de 3.
- accessibility-review sobre lo que agrega la ficha: sin Critical ni Major. Lo que ya estaba: el brillo
  de foco de `.rueda` (`#ff8a3d55`, 33 % de opacidad) probablemente no llega a 3:1; va como idea a
  `ALCANCE.md` (Ruleta, WCAG 2.4.7/1.4.11).

Skills del repo: accessibility-review (2.4.1, 2.4.7 y 1.4.11 medidos; 0 Critical, 0 Major en la ficha), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
