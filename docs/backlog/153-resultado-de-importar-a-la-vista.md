# 153. El resultado de importar a la vista y anunciado

estado: implementado
candado: revisor 2026-12-22T20:46Z
rama: claude/equipo-dev/153-resultado-de-importar-a-la-vista
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#150 (estudio de UX R6-4, WCAG 4.1.3)
archivos: frontend/src/importacion.js, frontend/src/importacion.test.js, frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/humo.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0207Z-ciYoKui, dev 20261222T1954Z-vgn395c

## PR

## Que gana quien usa la app

Al apretar "Importar replays" el resultado ("3 partidas importadas", "No había
partidas nuevas para importar.") se ve aunque estes abajo en la pagina, y un
lector de pantalla lo anuncia.

## Criterios de aceptacion

- [ ] El aviso de importacion vive en un contenedor fijo a la vista
      (`position: fixed` o junto al boton de la cabecera) con `role="status"`
      (`aria-live="polite"`), presente en el DOM desde el inicio para que el
      anuncio funcione.
- [ ] Mientras importa, el boton o el aviso muestra el progreso que ya da
      `/api/import/progress/` (sin endpoints nuevos).
- [ ] El aviso dice el conteo con la etiqueta que ya arma `importacion.js`;
      vitest de esa logica si cambia.
- [ ] e2e: con la pagina desplazada abajo, apretar Importar sobre una base
      ya importada muestra el aviso dentro del viewport y en un elemento
      `role="status"`; el foco no salta.
- [ ] El aviso se puede cerrar o se va solo sin perder lo que dice para
      lectores de pantalla; consola limpia.

## Fuera de alcance

- Cambiar como importa el backend o el vigilante automatico.

## Diseno

(arquitecto 20261222T0207Z-ciYoKui, sobre dev c6a94dd) Filtros duros: pasa (solo frontend; sin red
nueva, dependencias, POST ni endpoints: usa `/api/import/` y `/api/import/progress/` como hoy). Una
forma obvia: sin consenso ni arena.

**Implementar despues de que #140 se mergee**: comparte `frontend/src/styles.css` con la rama de la
140 (`revisado`). Choque de contexto, no de logica.

**Lo que ya esta y lo que falta.** `App.jsx:216` ya tiene un `<div role="status">` presente desde el
inicio (lo afirma `accesibilidad.spec.js:46`), asi que el anuncio funciona; lo que falla es que vive
arriba de `main` y con la pagina desplazada queda fuera de la vista. El progreso (criterio 2) ya lo
muestra el boton de la cabecera, que es `sticky` (`etiquetaImportacion`: "Importando 3 de 10"): se
deja como esta y el e2e lo afirma. Falta: llevar el aviso a la vista, poder cerrarlo y que el texto
del manual salga de `importacion.js`.

**Decisiones anotadas:**
- `position: fixed` abajo y al centro, no `popover`: el contenedor `role="status"` tiene que estar
  siempre renderizado para que el lector anuncie, y un popover cerrado es `display: none`. La guia
  `persistent-toast-notifications` de modern-web-guidance admite el fijo como camino sin popover, y
  su polyfill seria una dependencia (prohibido).
- Se cierra con un boton, no se va solo: un aviso de error ("Error al importar: …") no puede
  desaparecer antes de leerlo (WCAG 2.2.1). Se reemplaza en la proxima importacion, como hoy.
- Texto del manual (ux-copy, mismas palabras que el aviso automatico): "Se importó 1 partida nueva." /
  "Se importaron 3 partidas nuevas.", con " 2 con error: el detalle está en Datos." si hubo errores;
  "No había partidas nuevas para importar." queda igual (lo afirman dos e2e) y "Error al importar:
  …" tambien.

**Archivos y por que:**

- `frontend/src/importacion.js`: `avisoManual(job)` puro, con `partidas(n)` que ya esta: `job.error`
  -> `Error al importar: <error>`; `count` > 0 -> "Se importó/Se importaron N partida(s) nueva(s)." +
  errores; 0 -> "No había partidas nuevas para importar." + " N con error." si hubo.
- `frontend/src/importacion.test.js`: `avisoManual` con 1, 3, 0, 0 con errores, 2 con 1 error y
  `error`.
- `frontend/src/App.jsx`: `runImport` usa `avisoManual(job)` en vez de armar el texto en linea. Al
  final de `main` (despues de `Suspense`), un `<div className="aviso-flotante">` siempre presente con
  dos hijos: el `<div role="status">` de hoy (se mueve, sigue siempre renderizado y lleva solo el
  texto, dentro de su `.panel` como ahora) y, solo con `flash`, un `<button className="btn small"
  onClick={cerrarAviso}>Cerrar</button>` **fuera** del status, asi el texto del status no suma
  "Cerrar" y los e2e que lo afirman exacto no cambian. `cerrarAviso` hace `setFlash(null)` y devuelve
  el foco al boton de importar de la cabecera (`ref` nuevo en ese boton): el boton Cerrar desaparece
  y sin eso el foco caeria al `body`. El foco no se mueve al aparecer el aviso (criterio 4). El panel
  de progreso "Leyendo X · n de N" se queda donde esta (el boton sticky ya dice el avance).
- `frontend/src/styles.css`: `.aviso-flotante { position: fixed; left: 50%; bottom: 16px; transform:
  translateX(-50%); z-index: 30; width: min(560px, calc(100vw - 32px)); }` y `.aviso-flotante:has(.panel) { display: flex; gap: 12px; align-items: center; }`
  y `.aviso-flotante .panel { flex: 1; margin: 0; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45); }`. `z-index` sobre la topbar (20). Sin animacion.
- `frontend/e2e/humo.spec.js` (al lado de `humo.spec.js:1600`), un test nuevo `el resultado de
  importar se ve aunque la pagina este abajo`: `goto('/')`, `window.scrollTo(0, document.body.scrollHeight)`,
  clic en "Importar replays" de `.topbar`; el `role="status"` tiene "No había partidas nuevas para
  importar." y su `boundingBox()` cae dentro del viewport; `document.activeElement` sigue siendo el
  boton de importar; clic en "Cerrar": el status queda vacio (`toHaveText('')`) y el foco vuelve al
  boton; consola limpia. Los dos e2e que ya buscan el texto (`humo.spec.js:1610`,
  `accesibilidad.spec.js:52`) siguen igual.

**Tests:** vitest de `avisoManual`; el e2e nuevo; los dos existentes sin tocar.

**Orden:** vitest en rojo -> `avisoManual` -> `App.jsx` -> CSS -> e2e -> `check.sh`.

**Puede romperse:** a 390 px el aviso tapa el pie de la pagina mientras esta abierto: por eso se
cierra. `accesibilidad.spec.js:52` y `humo.spec.js:1610` buscan el texto exacto en el status: no
cambian porque el boton Cerrar queda fuera de el. `ajustes.spec.js` usa su propio `.flash` (Ajustes),
no este.

**Verificacion manual:** en el PC, bajar hasta el fondo del Inicio, apretar "Importar replays": el
aviso aparece abajo al centro; "Cerrar" lo saca y el foco queda en el boton. Con NVDA o Narrador,
el resultado se anuncia.

Skills: no aplica (patron del repo; guia persistent-toast-notifications de modern-web-guidance, sin su polyfill).
Skills del repo: ux-copy (mismas palabras que el aviso automatico; error persistente), accessibility-review (WCAG 4.1.3 status siempre presente, 2.2.1 sin cierre por tiempo, foco devuelto al cerrar), testing-strategy (texto en vitest, posicion y foco en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1954Z-vgn395c, contexto nuevo de la rotacion de loops, sobre dev 46751ee)

Quedo el diseno completo:

- `importacion.js`: `avisoManual(job)` puro: `error` manda («Error al importar: …»); con partidas, «Se importó 1 partida nueva.» / «Se importaron N partidas nuevas.»; sin partidas, «No había partidas nuevas para importar.» como antes; los errores por partida suman « N con error: el detalle está en Datos.».
- `importacion.test.js`: 6 de `avisoManual` (singular, plural, sin nada nuevo, errores con y sin partidas, `error` sobre el conteo, respuesta sin conteo).
- `App.jsx`: `runImport` usa `avisoManual`; el `role="status"` se mueve al final de `main`, dentro de `.aviso-flotante`, siempre renderizado y solo con el texto; «Cerrar» (nombre accesible «Cerrar el aviso») va fuera del status y devuelve el foco al boton de importar (`ref` nuevo). El foco no se mueve al aparecer el aviso. El progreso sigue en el boton sticky («Importando 3 de 10») y en el panel «Leyendo …», como estaban.
- `styles.css`: `.aviso-flotante` fijo abajo y al centro (`z-index` 30, sobre la barra), `min(560px, 100vw - 32px)`; con texto el contenedor es la tarjeta (`:has(.panel)`), asi Cerrar queda dentro.
- `humo.spec.js`: `el resultado de importar se ve aunque la pagina este abajo` (pagina desplazada mas de 300 px, el status con el texto exacto y dentro del viewport, el foco sigue en el boton, Cerrar vacia el status, quita el boton y devuelve el foco). `accesibilidad.spec.js:46` y `humo.spec.js` (el del POST JSON) siguen sin tocar y en verde.

Desvios del diseno: (1) el boton de importar pasa de `disabled` a `aria-disabled` mientras importa (sin `onClick`): con `disabled`, Chromium soltaba el foco al `body` al apretarlo y el e2e del criterio 4 caia en `toBeFocused` («Received: inactive»); `.btn[aria-disabled='true']` se ve igual que `:disabled` y el primario no se ilumina con el hover. (2) Con errores y sin partidas nuevas, el texto tambien manda a Datos (« 2 con error: el detalle está en Datos.»), igual que con partidas: el diseno lo dejaba en « N con error.». (3) El contenedor lleva el aspecto de tarjeta en vez del `.panel` interno, para que Cerrar quede dentro de ella.

TDD: `npx vitest run src/importacion.test.js` en rojo antes del codigo (`TypeError: avisoManual is not a function`, 6 fallos), despues 18 en verde; el e2e nuevo en rojo antes del codigo (`toBeInViewport`: «viewport ratio 0»), despues rojo en el foco (`toBeFocused`, el `disabled`), despues verde.

Revision ciega (eje de estandares, `revision.md`): pasada propia del lider sobre el diff sin `docs/backlog` (este contexto no lanza subagentes): aprobar, 1 LOW arreglado (el hover del primario con `aria-disabled` lo hacia parecer activo).

Verificacion: `verificar.sh` VERDE 5257cbfa6 en 264s (1472 tests backend, 520 vitest, 159 e2e); VERDE 9b2b57f09 en 271s (1472, 520, 159) sobre el commit con el arreglo del hover.

Verificar en el PC: bajar hasta el fondo del Inicio y apretar «Importar replays»: el aviso aparece abajo al centro; «Cerrar» lo saca y el foco queda en el boton. Con NVDA o Narrador, el resultado se anuncia.

Skills: no aplica (patron del repo).
Skills del repo: modern-web-guidance (`persistent-toast-notifications`: «Use popover="manual" so the notification stays visible until explicitly closed»; se tomo que no se cierre solo y el Cerrar explicito, y el fijo sin popover que el diseno eligio porque el status tiene que estar siempre en el DOM y el polyfill seria dependencia), ux-copy (las palabras del aviso automatico sin «sola»; «Cerrar el aviso» contiene el texto visible), accessibility-review (WCAG 4.1.3 status siempre presente, 2.2.1 sin cierre por tiempo, 2.4.3 el foco no se pierde al importar ni al cerrar), test-driven-development (rojo visto en vitest y en el e2e), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=1 LOW (1 arreglado; pasada propia) · verificación=—

## Para el humano

(nada)
