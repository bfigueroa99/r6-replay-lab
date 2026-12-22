# 150. Saltar al contenido y foco visible

estado: revisado
candado: qa 2026-12-22 12:03
rama: claude/equipo-dev/150-saltar-al-contenido-y-foco-visible
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#147 (estudio de UX R6-1, WCAG 2.4.1 y 2.4.7)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/accesibilidad.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0031Z-c9P6Dh3, dev 20261222T0302Z-c6mrFb2, revisor 20261222T1125Z-cS1oMMZ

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

## Diseno

(arquitecto 20261222T0031Z-c9P6Dh3, sobre dev 0e8d064) Filtros duros: pasa
(solo frontend: un enlace, un `id`, CSS y un e2e; sin red, sin dependencias,
sin POST, sin datos). Una sola forma obvia: sin arena ni consenso.

Implementar despues de que #140 se mergee: la 140 (`implementado`) tambien
toca `frontend/src/styles.css`. Los cambios de aca son aditivos (reglas nuevas
al final de la seccion de base), asi que el merge deberia ser limpio; la
espera es por la regla de archivos ocupados.

**Regla.** El enlace de salto **no cambia la URL**: `href="#contenido"` solo
para que sea un enlace con destino, y `onClick` con `preventDefault()` y
`document.getElementById('contenido')?.focus()`. Con `BrowserRouter`, dejar
que el navegador ponga `#contenido` en la URL pisaria el hash que el detalle
de partida lee para abrir una ronda (`MatchDetail.jsx:62`, `#ronda-N`) y lo
mandaria a `indiceDeAncla` con un ancla que no es de ronda. El foco va a
`<main id="contenido" tabIndex={-1}>`, que no muestra contorno al recibirlo
(es un contenedor, no un control).

**Archivos:**
- `frontend/src/App.jsx`: primer hijo de `<div className="app">`, antes de
  `<header>`: `<a className="saltar" href="#contenido" onClick={...}>Saltar al
  contenido</a>`; `<main>` pasa a `<main id="contenido" tabIndex={-1}>`.
  Comentario de por que no cambia el hash.
- `frontend/src/styles.css`, en la seccion de base (cerca de `body`):
  - `.saltar`: `position: absolute; left: 12px; top: -48px;` con el aspecto
    de `.btn.primary` (fondo `--accent`, texto `#1a1005`, padding, radio,
    `z-index` sobre la barra); `.saltar:focus { top: 8px; }`. Oculto
    fuera de pantalla y no con `display: none`, para que siga en el orden de
    Tab.
  - `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }`
    global. `.th-orden:focus-visible` (offset -2px, dentro de la celda) y
    `.rueda:focus-visible` (`outline: none` con su sombra) ya son mas
    especificas y ganan: no se tocan.
  - `main:focus { outline: none; }` (el destino del salto).
  - `body.streamer .saltar { display: none; }` junto a las reglas del modo
    streamer: ahi no hay barra que saltar.
- `frontend/e2e/accesibilidad.spec.js`, tests nuevos (consola limpia con
  `vigilarConsola`, como el resto del archivo):
  - `el primer tab enfoca saltar al contenido y lleva el foco al contenido`:
    `goto('/tendencias')`, `Tab` -> el enfocado es el link "Saltar al
    contenido" y es visible (`toBeVisible()` y su `boundingBox().y >= 0`);
    `Enter` -> el enfocado es `main#contenido`; `Tab` otra vez -> el
    enfocado esta dentro de `main` (`closest('main')`) y no dentro de
    `header`; la URL no cambio (`page.url()` igual a antes).
  - `saltar al contenido no pisa la ronda del detalle`: `goto` a
    `/partidas/<id>#ronda-2` (id del primer item de `/api/matches/`), `Tab`,
    `Enter` -> `page.url()` sigue terminando en `#ronda-2`.
  - `el foco de teclado se ve con un contorno de 2 px`: `goto('/')`, `Tab`
    dos veces (el segundo es el primer link de la barra), `getComputedStyle`
    del enfocado: `outlineWidth` `2px`, `outlineStyle` `solid`; despues un
    `click` con el mouse en otro link de la barra y su `outlineStyle` es
    `none` (el mouse no dispara `:focus-visible` en un link).
- Sin vitest: no hay logica pura nueva (el `onClick` son dos lineas).

**Contraste (criterio 3, spike en el scratchpad):** `--accent` #ff8a3d contra
`--bg` 8,07:1, `--bg-soft` 7,38:1, `--panel` 7,14:1 y `--panel-2` 6,51:1:
todos sobre 3:1 (WCAG 1.4.11). QA lo vuelve a medir en Chromium.

**Orden:** e2e en rojo -> `App.jsx` -> `styles.css` -> e2e en verde ->
`check.sh` completo.

**Puede romperse:** los e2e que cuentan `Tab` desde el principio de la pagina
(`accesibilidad.spec.js:11` ordena una tabla con el teclado: si arranca con
`Tab` desde arriba, suma uno). Un e2e que busque `getByRole('link')` por
indice en toda la pagina: el primer link pasa a ser el de salto. El Dev
corre `git grep -n "keyboard.press('Tab')" frontend/e2e` y ajusta lo que
cuente desde el inicio, sin cambiar lo que afirma.

**Verificacion manual:** `runserver`, cualquier pagina, `Tab`: aparece
"Saltar al contenido" arriba a la izquierda; `Enter` y `Tab`: el foco cae en
el primer control del contenido, con contorno naranja de 2 px.

Skills: no aplica (WCAG ya citado en la ficha; sin dominio nuevo).
Skills del repo: modern-web-guidance (`guides/accessibility/accessibility.md`: skip link y `:focus-visible`; el Dev la lee antes del JSX y el CSS), testing-strategy (sin logica pura: todo e2e, que es donde se ve el foco), accessibility-review (criterios 2.4.1, 2.4.7 y 1.4.11; QA la corre).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T0302Z-c6mrFb2, sobre dev e859cd0)

Quedo el diseno completo:

- `App.jsx`: primer hijo de `.app`, el enlace «Saltar al contenido» (`href="#contenido"`, `onClick` con
  `preventDefault` y foco a `main`, sin tocar el hash por el `#ronda-N` del detalle); `<main
  id="contenido" tabIndex={-1}>`.
- `styles.css`, junto a `.solo-lector`: `.saltar` fuera de pantalla (`top: -48px`) y a la vista con
  foco (`top: 8px`), con el aspecto de `.btn.primary`; `:focus-visible` global de 2 px en `--accent`
  con separacion de 2 px; `main:focus { outline: none; }`; `body.streamer .saltar` oculto.
  `.th-orden` y `.rueda` conservan la suya (mas especificas).
- `e2e/accesibilidad.spec.js`: los tres tests del diseno.

Desvios: (1) el test del primer Tab espera a que el chunk diferido de Tendencias pinte sus filtros
antes del Tab (sin eso el foco salia de `main`, que estaba vacio); (2) el test del detalle afirma
ademas que la ronda activa sigue siendo «R2» antes y despues del salto. Ningun e2e existente contaba
Tab desde el inicio (`git grep "keyboard.press('Tab')" frontend/e2e`: ninguno).

Causa (tipo bug, `systematic-debugging` fases 1-3): no habia enlace de salto ni regla de foco; el
contorno era el de fabrica. Rojo antes del codigo: `npx playwright test e2e/accesibilidad.spec.js`
-> 3 failed, 8 passed (`toBeFocused` sin «Saltar al contenido»; `outlineWidth` distinto de 2px).
El tipo `omc-test-engineer` no existe en la sesion: los tests son los del diseno.

Revision ciega (eje de estandares, `revision.md`; `omc-code-reviewer` como subagente con su archivo
de agente): aprobar, 2 LOW, los dos corregidos: el e2e del detalle no miraba la ronda activa; el
comentario del contorno no decia que un campo de texto lo muestra tambien con el mouse (Chrome).

Merge de prueba contra la 154 (tambien toca `styles.css`): `git merge-tree` limpio.

Verificacion: `verificar.sh` VERDE 700816ffe en 247s (1472 tests backend, 485 vitest, 133 e2e).

Skills: no aplica (WCAG ya citado en la ficha).
Skills del repo: modern-web-guidance (guides/accessibility/accessibility.md, «Skip links»: destino con `tabindex="-1"`), systematic-debugging (causa antes del arreglo; el race del chunk diferido visto con la ascendencia del foco), test-driven-development (rojo visto en el e2e), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=2 LOW (2 arreglados) · verificación=—

## Revision 2026-12-22 sobre 9f4e54d

(revisor 20261222T1125Z-cS1oMMZ; la rama con `origin/dev` 95008a6 fusionado, que trae la 154; `styles.css` se fusiono solo, sin conflicto)

Veredicto: aprobar -> `revisado`.

Partida en verde: `verificar.sh` VERDE 9f4e54d93 en 204s (1472 tests backend, 493 vitest, 135 e2e).

Revision a ciegas, eje de estandares (`revision.md`; diff de un solo tema y 109 lineas: sin eje de intencion; sin seguridad: solo frontend, sin POST, red ni dependencias), con un subagente que siguio el archivo de `omc-code-reviewer` (el tipo no existe en la sesion): aprobar, 2 LOW. Comprobo sin correrlo que el e2e cae sin cada pieza: sin el enlace (`toBeFocused`), sin `.saltar:focus` (`boundingBox().y >= 0`), sin `preventDefault` (`page.url()`), sin la regla global (2 px) y con `:focus` en vez de `:focus-visible` (la parte del clic); y que `.th-orden:focus-visible` y `.rueda:focus-visible` siguen ganando por especificidad, igual que `main:focus` sobre la global.

Confirmados por el lider (leidos en el codigo):
- [test] LOW `frontend/e2e/accesibilidad.spec.js:277-278`: «saltar al contenido no pisa la ronda del detalle» pide `/api/matches/` sin `limit` y adivina la forma (`matches ?? results ?? partidas`); el resto del archivo usa `?limit=N` y `{ matches }`. Arreglo: `const { matches } = await (await request.get('/api/matches/?limit=1')).json()`.
- [test] LOW `frontend/e2e/accesibilidad.spec.js:288-289`: el comentario dice que el salto «no re-monta el detalle», pero la segunda `toHaveText('R2')` pasaria igual con el bug; lo que lo detecta es `toMatch(/#ronda-2$/)`. Arreglo: que el comentario diga que se verifica la URL, o quitar esa asercion.

Ficha: criterio 1 (enlace primero, visible con foco, lleva a `main#contenido`, el Tab siguiente cae en el contenido) y criterio 4 (`:focus-visible`, clic sin contorno, consola limpia) cubiertos por el e2e; criterio 2 (2 px en `--accent`, separacion 2 px, `.th-orden` y `.rueda` con la suya) por el e2e de `outline-width` y la lectura de `styles.css`; criterio 3 (contraste 3:1 del contorno) lo mide la QA. Diff dentro de `archivos:`. Fuera de alcance respetado (la barra no cambia). Sin `console.log`; el texto de UI no lleva tildes que falten.

Skills del repo: omc (receta 2: eje de estandares a ciegas; 2 LOW confirmados), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=2 LOW (0 arreglados, confirmados) · verificación=—

## Para el humano

(nada)
