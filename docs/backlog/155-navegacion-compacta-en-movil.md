# 155. Navegacion compacta en movil

estado: en curso 2026-12-22
candado: dev 2026-12-22T19:41Z
rama: claude/equipo-dev/155-navegacion-compacta-en-movil
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-5)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/src/pages/Dashboard.jsx, frontend/e2e/navegacion-movil.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T1125Z-cS1oMMZ, dev 20261222T1934Z-cDJa3LC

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

## Para el humano

(nada)
