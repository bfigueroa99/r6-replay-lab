# 155. Navegacion compacta en movil

estado: aprobado
candado: release 2026-12-22T20:39Z
rama: claude/equipo-dev/155-navegacion-compacta-en-movil
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-5)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/src/pages/Dashboard.jsx, frontend/e2e/navegacion-movil.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T1125Z-cS1oMMZ, dev 20261222T1934Z-cDJa3LC, revisor 20261222T1954Z-vgn395c, qa 20261222T2029Z-vpl079i

## PR

## Que gana quien usa la app

En el telefono el contenido empieza arriba: hoy las 10 secciones ocupan tres
filas (~290 px) antes del titulo. En escritorio, la rejilla de tarjetas del
inicio no deja una segunda fila medio vacia.

## Criterios de aceptacion

- [ ] Bajo 600 px de ancho la navegacion se colapsa en un boton "Menú" con
      `aria-expanded` y `aria-controls`, que abre la lista completa; Escape
      la cierra y devuelve el foco al boton. Sobre 600 px no cambia.
- [ ] A 390 px de ancho el `h1` de la pagina empieza a menos de 160 px del
      borde superior (e2e).
- [ ] La rejilla de tarjetas del inicio reparte las 9 tarjetas sin una fila
      con menos de la mitad ocupada en 1280 px (por ejemplo 5+4 o 3x3).
- [ ] Los e2e de navegacion existentes siguen verdes; uno nuevo navega con
      el menu a 390 px.

## Fuera de alcance

- Barra inferior tipo app (variante descartada por ahora: el menu es la
  opcion reversible y mas chica).

## Diseno

(arquitecto 20261222T1125Z-cS1oMMZ, sobre dev 95008a6) Filtros duros: pasa (solo frontend: un boton,
estado local y CSS; sin red, dependencias, POST ni datos). Una forma obvia (el patron de boton de
divulgacion con `aria-expanded`): sin consenso ni arena.

**Implementar despues de que #150 se mergee**: comparte `frontend/src/App.jsx` y `frontend/src/styles.css`
con la rama de la 150, y `styles.css` tambien con la 152 (implementar despues de #152). Choque de contexto,
no de logica: las reglas nuevas van en bloques propios.

**Medido hoy (spike en el scratchpad, `seed_demo`, Chromium):** a 390 px la `.topbar` mide 185 px (marca
21, `.nav` 107 en tres filas, `.topbar-right` 28) y el `h1` empieza en 197 px; con la `.nav` colapsada en
un boton en la fila de la marca queda en ~95 px, bajo los 160 del criterio sin esconder nada mas. A 1280
px las 9 tarjetas del Inicio caen 7+2.

**Decisiones anotadas:**
- Corte en **600 px** (`max-width: 599px`), como pide el criterio; sobre eso la barra no cambia.
- El boton dice **«Menú»** (ux-copy: corto, con tilde) y no un icono solo: no hay iconos en la barra y
  el texto es su nombre accesible.
- El menu se cierra al navegar (cambio de `location.pathname`), con Escape (foco al boton) y con el
  mismo boton. No se cierra al hacer clic afuera: no hace falta para el criterio y evita un listener
  global.
- Tarjetas: **5+4** sobre 900 px y **3x3** entre 600 y 899 px; bajo 600, el `auto-fit` de hoy.

**Archivos y por que:**
- `frontend/src/App.jsx`: `const [menuAbierto, setMenuAbierto] = useState(false)` y un `useRef` al boton.
  Entre `.brand` y `<nav>`: `<button type="button" className="btn small menu-boton" aria-expanded={menuAbierto}
  aria-controls="navegacion" onClick={() => setMenuAbierto((a) => !a)}>Menú</button>`. `<nav>` pasa a
  `<nav id="navegacion" className={menuAbierto ? 'nav abierta' : 'nav'} aria-label="Secciones"
  onKeyDown={...}>`: con `Escape` y el menu abierto, `setMenuAbierto(false)` y `boton.current.focus()`. El
  boton tambien escucha Escape (si el foco esta en el). Un `useEffect` sobre `location.pathname` cierra el
  menu. Sobre 600 px el boton no se ve y `.nav` se ve siempre, abierta o no.
- `frontend/src/styles.css`, junto a `.nav`: `.menu-boton { display: none; }` y un bloque
  `@media (max-width: 599px) { .menu-boton { display: inline-flex; margin-left: auto; } .nav { display:
  none; order: 3; width: 100%; flex-direction: column; } .nav.abierta { display: flex; } .topbar-right {
  margin-left: 0; } }` (el `order` deja la lista abierta debajo de la marca y el boton, sobre la fila de la
  derecha). `body.streamer .menu-boton { display: none; }` con las reglas del modo streamer. Tarjetas:
  clase nueva `.kpis.kpis-9` con `@media (min-width: 900px) { grid-template-columns: repeat(5,
  minmax(0, 1fr)); }` y `@media (min-width: 600px) and (max-width: 899px) { grid-template-columns:
  repeat(3, minmax(0, 1fr)); }`.
- `frontend/src/pages/Dashboard.jsx:84`: el `div.kpis` de las 9 tarjetas pasa a `className="kpis kpis-9"`.
  El de «Partidas ganadas» (`:360`, 4 tarjetas) no cambia.
- `frontend/e2e/navegacion-movil.spec.js` (nuevo, `vigilarConsola`):
  - `a 390 px el menu se abre, navega y se cierra` (viewport 390x844): el boton «Menú» tiene
    `aria-expanded="false"` y la lista `#navegacion` no se ve; clic: `aria-expanded="true"`, se ven los 10
    enlaces; clic en «Duelos»: URL `/duelos`, `h1` visible y el menu cerrado otra vez.
  - `Escape cierra el menu y devuelve el foco al boton`: abrir con teclado (foco en el boton, Enter), Tab al
    primer enlace, Escape: `aria-expanded="false"` y el boton enfocado.
  - `a 390 px el titulo empieza arriba`: en `/`, `boundingBox()` del `h1` con `y < 160`.
  - `sobre 600 px no hay boton de menu` (viewport 1280x900): «Menú» no se ve y los 10 enlaces si.
  - `las 9 tarjetas del Inicio no dejan una fila medio vacia` (1280x900): agrupar los `.kpis-9 > .stat`
    por `boundingBox().y`; toda fila tiene al menos la mitad de las tarjetas de la fila mas larga.
- Los e2e que navegan con la barra (`humo.spec.js`, `filtros-url.spec.js`, `accesibilidad.spec.js`)
  corren a 1280 px y no cambian.

**Tests:** los 5 e2e (es CSS y comportamiento del DOM; sin logica pura que valga un vitest).

**Orden:** e2e en rojo -> App.jsx -> CSS -> Dashboard -> `check.sh`.

**Puede romperse:** un e2e que use `getByRole('navigation')` sin nombre (ahora la `nav` lleva
`aria-label`); `accesibilidad.spec.js` cuenta encabezados o regiones (el `nav` ya era un landmark). Con
la 150 en dev, el primer Tab sigue siendo «Saltar al contenido»; el boton queda despues de la marca.

**Verificacion manual:** en el PC, ventana angosta (o 390 px en las herramientas del navegador): la barra
ocupa dos filas, «Menú» abre la lista, Escape la cierra; en 1280 px el Inicio muestra las tarjetas en 5+4.

Skills: no aplica (patron del repo y de WAI-ARIA: boton de divulgacion).
Skills del repo: accessibility-review (boton con aria-expanded y aria-controls, Escape devuelve el foco, nav con nombre), ux-copy («Menú», con tilde), testing-strategy (todo en e2e: es disposicion y teclado).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1934Z-cDJa3LC, turno de la rotacion de loops, sobre dev 50f3b1a, que ya trae la 150, la 151 y la 152)

Quedo el diseno completo:

- `App.jsx`: boton «Menú» (`btn small menu-boton`, `aria-expanded`, `aria-controls="navegacion"`) entre la marca y la `nav`; la `nav` lleva `id="navegacion"`, `aria-label="Secciones"` y la clase `abierta` cuando el menu esta abierto. Se cierra con el mismo boton, con Escape (en el boton o en la lista; el foco vuelve al boton), al cambiar `location.pathname` y al elegir cualquier seccion.
- `styles.css`: `.menu-boton` oculto por defecto; bajo 600 px (`max-width: 599px`) el boton aparece en la fila de la marca y la `nav` se esconde salvo `.abierta` (columna a lo ancho). Las 9 tarjetas del Inicio (`.kpis.kpis-9`): 5 columnas desde 900 px y 3 entre 600 y 899 px; bajo 600 queda el `auto-fit`.
- `Dashboard.jsx`: el `div.kpis` de las 9 tarjetas pasa a `kpis kpis-9` (el de «Partidas ganadas» no cambia).
- `e2e/navegacion-movil.spec.js` (nuevo, 8, `vigilarConsola`): los 5 del diseno (abrir, navegar y cerrar a 390 px; Escape devuelve el foco; `h1` con `y < 160` a 390 px; sin boton y con las 10 secciones a 1280 px; ninguna fila de tarjetas con menos de la mitad a 1280 px) y 3 de la revision ciega (elegir una seccion con el teclado deja el foco en el boton; tocar la seccion actual cierra el menu; a 568x320 la ultima seccion del menu abierto se alcanza).

Desvios del diseno, todos por la revision ciega: (1) la lista no lleva `order: 3`; lo lleva `.topbar-right` (`order: 1`), asi la lista abierta queda pegada al boton y el Tab sigue el orden visual (WCAG 2.4.3); (2) la lista abierta tiene `max-height: 60vh` con `overflow-y: auto`: la barra es sticky y, en un telefono apaisado, los ultimos enlaces quedaban fuera de alcance; (3) cerrar al elegir una seccion (el `onClick` de cada `NavLink`) ademas del efecto sobre `pathname`, que no corre si la seccion es la actual, y el foco al boton para que no caiga al `body`; (4) sin `body.streamer .menu-boton`: el modo streamer ya esconde toda la `.topbar`.

TDD: los 5 e2e del diseno en rojo antes del codigo (`locator resolved to 0 elements` para el boton y `.kpis-9`), despues en verde; los 3 de la revision en rojo (`toBeFocused`, `aria-expanded` seguia en `true`, `toBeInViewport`) antes del arreglo, despues en verde, junto con `objetivos-de-toque`, `accesibilidad` y `humo` (122 en verde).

Revision ciega (eje de estandares, `revision.md`; subagente general con el archivo de `omc-code-reviewer`): corregir, 2 MEDIUM y 4 LOW, 5 arreglados (los de arriba). Queda el LOW de la tilde de «Menú» en un comentario del e2e: es la cita literal del texto de la UI.

Verificacion: `verificar.sh` VERDE e0fa63602 en 268s (1472 tests backend, 507 vitest, 159 e2e).

Verificar en el PC: ventana angosta (o 390 px en las herramientas del navegador): la barra ocupa dos filas, «Menú» abre la lista, Escape la cierra; en 1280 px el Inicio muestra las tarjetas en 5+4.

Skills: no aplica (patron de WAI-ARIA: boton de divulgacion).
Skills del repo: accessibility-review (boton de divulgacion con `aria-expanded` y `aria-controls`, `nav` con nombre, Escape y la eleccion devuelven el foco, orden del Tab), ux-copy («Menú», con tilde), testing-strategy (todo en e2e: es disposicion y teclado), test-driven-development (rojo visto en los 8 e2e antes del codigo), verification-before-completion (verde a la vista en este turno). `modern-web-guidance` no se leyo: el patron ya estaba fijado en el diseno.
OMC: plan=— · revisión=2 MEDIUM y 4 LOW (5 arreglados) · verificación=—

## Revision 2026-12-22 sobre 609af3f

(revisor 20261222T1954Z-vgn395c, contexto nuevo de la rotacion de loops; la rama con `origin/dev` 46751ee fusionado, que trae la 156: merge sin conflictos en `App.jsx`, `Dashboard.jsx` y `styles.css`)

Veredicto: aprobar -> `revisado` (sin CRITICAL ni HIGH).

Partida en verde: `verificar.sh` VERDE 609af3fbe en 292s (1472 tests backend, 514 vitest, 166 e2e), con los «¿Qué es?» de la 156 dentro de las tarjetas `kpis-9`.

Revision a ciegas en dos ejes (`revision.md`; diff de ~214 lineas sin la ficha), hechas por el lider como pasada propia (este contexto no lanza subagentes): estandares sobre el diff solo, aprobar con 1 LOW; intencion contra «Que gana», los criterios y «Fuera de alcance», aprobar sin hallazgos. Sin seguridad: solo frontend, sin POST, red ni dependencias.

Ejercitado en Chromium (script en el scratchpad, `runserver` con base vacia y sembrada desde `factories.py`, consola limpia): `h1` a 93 px (sembrada) y 147 px (vacia) a 390 px; boton «Menú» bajo 600 px y no desde 600; tarjetas del Inicio 3+3+3 de 600 a 899 px y 5+4 desde 900 (1024 y 1280 incluidos), ninguna tarjeta desborda; menu abierto a 390: 10 enlaces de 33 px o mas, lista de 366 px; elegir «Partidas» navega, cierra y deja el foco en el boton; abierto a 390 y agrandado a 1280, un clic en «Duelos» deja el foco en el enlace y al volver a 390 el menu esta cerrado.

Confirmados por el lider:
- [bug] LOW `frontend/src/App.jsx:173`: con el menu abierto, tocar fuera (el contenido) no lo cierra, y Escape solo lo cierra si el foco esta en el boton o en la lista. Repro: 390x800, «Menú», clic en (200, 780): `aria-expanded` sigue en `true` y la lista tapa 366 px del contenido bajo la barra sticky; con el foco en `main`, Escape tampoco. El patron de divulgacion no lo exige y el criterio 1 (Escape desde el menu) se cumple. Arreglo sugerido, si se quiere: cerrar en un `pointerdown` fuera de `.topbar`.

Descartado: a 320 px el Inicio sembrado tiene scroll horizontal (332 de 320), pero lo causan los paneles «Ataque vs defensa» y «Últimas partidas», que esta ficha no toca (preexistente).

Ficha: criterio 1 cubierto (e2e de `aria-expanded`, `aria-controls`, Escape con foco al boton y 1280 sin boton); criterio 2 cubierto (e2e `el titulo empieza arriba`, y 93 px medidos); criterio 3 cubierto (e2e de filas, 5+4 medido); criterio 4 cubierto (166 e2e en verde, uno nuevo navega a 390). Diff dentro de `archivos:`; sin `console.log`; identificadores sin tildes, UI con tildes («Menú»).

Skills del repo: accessibility-review (boton de divulgacion, foco tras Escape y tras elegir, orden del Tab, 33 px), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=1 LOW (0 arreglados, confirmado; pasada propia en dos ejes) · verificación=—

## QA 2026-12-22 sobre 5f822dbc

(qa 20261222T2029Z-vpl079i, contexto nuevo de la rotacion de loops) Veredicto: `aprobado`.

- `check.sh`: `verificar.sh` VERDE 5f822dbc6 en 278s (1472 tests backend, 514 vitest, 166 e2e).
- `runserver` con base vacia (`migrate`) y sembrada (`migrate` + `seed_demo --force`), cada una con su
  `SQLITE_PATH`, `DATA_DIR` y `R6_ENV_FILE` en el scratchpad. `curl` a `/api/overview/` (la del Inicio)
  con `until=foo`, `page=-1`, `side=`, `map=&operator=`, `/api/filters/`, `/api/matches/?page=-1` y `/`:
  200 en las dos bases (la ficha no toca backend).
- Chunk inicial de `vite build`: JS 203,41 -> 203,89 kB (+0,2 %), CSS 15,73 -> 16,19 kB (dev 46751ee contra la rama).
- Chromium con Playwright (script en el scratchpad), Inicio, consola sin errores ni avisos:
  - Corte: boton «Menú» visible y lista escondida a 320, 390 y 599 px; sin boton y con la lista a 600, 899,
    900 y 1280 (criterio 1, «sobre 600 px no cambia»).
  - `h1` a 390 px: 93 px sembrada, 147 px vacia (criterio 2, < 160).
  - Tarjetas `kpis-9`: 3+3+3 a 599, 600 y 899; 5+4 a 900 y 1280 (criterio 3); 2+2+2+2+1 a 390.
  - Teclado a 390: Tab 1 «Saltar al contenido», Tab 2 «Menú» (contorno 2px solid naranja, `:focus-visible`),
    Enter -> `aria-expanded="true"`, Tab -> «Resumen», Escape -> `aria-expanded="false"` y foco en el boton.
    `aria-controls="navegacion"` apunta a un elemento que existe; abierta, la `nav` se anuncia como
    navegacion «Secciones» (cerrada esta en `display: none`, fuera del arbol, como corresponde).
  - Contraste medido: «Menú» 12,92:1; enlaces del menu 5,9:1 (inactivos, #8b98a9 sobre #151b24) y 5,94:1
    (activo, naranja sobre su fondo al 13 %). Boton 52x28 px, enlaces de 33 px o mas.
  - Navegar con el menu a «Duelos» y volver con Atras con el menu abierto: se cierra. Abierto a 390, a 1280
    la lista se ve en fila; elegir «Duelos» a 1280 y volver a 390: cerrado. A 568x320 la ultima seccion se alcanza.
  - accessibility-review: 0 Critical, 0 Major en lo que agrega la ficha. Sigue el LOW de la revision
    (tocar fuera no cierra), que no es criterio; va como idea T16 a `ALCANCE.md`.
  - Previo a la ficha: a 320 px el Inicio sembrado se desplaza 12 px de costado por los paneles «Ataque vs
    defensa» y «Últimas partidas» (`right=332`), no por la barra (`right` maximo de la `.topbar` 320).
    Va como idea T15 a `ALCANCE.md` (WCAG 1.4.10).
- Mutaciones (`E2E_CHROMIUM=/usr/bin/google-chrome npx playwright test e2e/navegacion-movil.spec.js`
  tras `vite build`): sin `botonMenu.current?.focus()` -> 2 rojos (Escape, elegir con teclado); sin
  `onClick={elegirSeccion}` -> 2 rojos (elegir con teclado, tocar la seccion actual); `kpis-9` con
  `auto-fit` en vez de 5 columnas -> 1 rojo (filas). Restaurado: `git status` limpio y el mismo
  `index-1_BgH0vF.js`.
- Sin migracion, parser, `recompute`, Electron ni `.ps1`; sin numeros nuevos en la UI (`validate-data` no
  aplica) ni pagina o panel nuevo (`design-critique` no aplica).
- Verificacion (receta 3 de OMC, pasada propia: este contexto no lanza subagentes): criterio 1 PASS
  (e2e y Chromium), 2 PASS (e2e y 93/147 px), 3 PASS (e2e y 5+4 medido), 4 PASS (166 e2e en verde, el
  nuevo navega a 390). PASS.

Skills del repo: accessibility-review (0 Critical, 0 Major; 1 Minor previo a T15 y el LOW de la revision a T16; contraste 12,92 y 5,9:1), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS (pasada propia)

## Para el humano

(nada)
