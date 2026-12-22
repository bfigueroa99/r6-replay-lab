# 155. Navegacion compacta en movil

estado: entregado
candado: -
rama: claude/equipo-dev/155-navegacion-compacta-en-movil
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-5)
archivos: frontend/src/App.jsx, frontend/src/styles.css, frontend/src/pages/Dashboard.jsx, frontend/e2e/navegacion-movil.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T1125Z-cS1oMMZ, dev 20261222T1934Z-cDJa3LC, revisor 20261222T1954Z-vgn395c, qa 20261222T2029Z-vpl079i, release 20261222T2029Z-vpl079i

## PR

**[equipo-dev][frontend] Navegación compacta en móvil**

### Que cambia

En el telefono (bajo 600 px) las 10 secciones pasan detras de un boton «Menú» en la fila de la marca, y el titulo de la pagina empieza a ~93 px en vez de ~197: antes la barra ocupaba tres filas. El menu se abre y cierra con el boton, se cierra con Escape y al elegir una seccion, y el foco vuelve al boton. En escritorio la barra no cambia y las 9 tarjetas del Inicio quedan en 5+4 (3x3 entre 600 y 899 px) en vez de 7+2.

### Por que esto y no otra cosa

Ficha 155, del estudio de UX (R6-5, jerarquia visual). Refs bfigueroa99/r6-replay-lab#151. Boton de divulgacion de WAI-ARIA (`aria-expanded`, `aria-controls`, `nav` con nombre). Se descarto la barra inferior tipo app con «Más»: el menu es la variante mas chica y reversible.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (ver el comentario del merge); la QA dio VERDE 5f822dbc6, 1472 tests backend, 514 vitest, 166 e2e.
- Tests nuevos: e2e `navegacion-movil.spec.js` (8): a 390 px el menu se abre, navega y se cierra; Escape cierra y devuelve el foco; elegir con el teclado deja el foco en el boton; tocar la seccion actual cierra; el `h1` empieza a menos de 160 px; a 568x320 la ultima seccion se alcanza; a 1280 px no hay boton y se ven las 10 secciones; las 9 tarjetas no dejan una fila medio vacia.
- QA en Chromium con base vacia y sembrada: corte exacto en 599/600 px, `h1` a 93 y 147 px, tarjetas 3+3+3 y 5+4, contraste 12,92:1 del boton y 5,9:1 de los enlaces, Tab y Escape, consola limpia; chunk JS inicial +0,2 %; mutaciones 3 de 3 en rojo.
- OMC: diseno `plan=— · revisión=— · verificación=—`; implementacion `plan=— · revisión=2 MEDIUM y 4 LOW (5 arreglados) · verificación=—`; revision `plan=— · revisión=1 LOW (0 arreglados, confirmado; pasada propia en dos ejes) · verificación=—`; QA `plan=— · revisión=— · verificación=PASS (pasada propia)`.
- Skills del repo: accessibility-review, ux-copy, testing-strategy, test-driven-development, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend (`App.jsx`, `styles.css`, una clase en `Dashboard.jsx`): sin backend, migracion ni numeros nuevos. Con el menu abierto, tocar fuera no lo cierra (LOW de la revision; idea T16 de `ALCANCE.md`). A 320 px el Inicio sembrado se desplaza 12 px de costado por dos paneles que la ficha no toca (previo; idea T15).

### Como probarlo en 2 minutos

1. `cd frontend; npm run build`, luego `cd ../backend; python manage.py runserver`.
2. En el navegador, 390 px de ancho (herramientas de desarrollo): la barra ocupa dos filas; «Menú» abre la lista, Escape la cierra con el foco en el boton, elegir «Duelos» navega y la cierra.
3. A 1280 px: sin boton, las 10 secciones en la barra y las tarjetas del Inicio en 5+4.

### Verificar en el PC

Ventana angosta (o 390 px en las herramientas del navegador): «Menú» abre la lista y Escape la cierra; en 1280 px el Inicio muestra las tarjetas en 5+4.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno (ideas T15 y T16 en `ALCANCE.md`).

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

(arquitecto 20261222T1125Z-cS1oMMZ, sobre dev 95008a6) Boton de divulgacion «Menú» bajo 600 px (`max-width: 599px`), `nav` con `id="navegacion"` y `aria-label="Secciones"`; se cierra al navegar, con Escape (foco al boton) y con el boton, no al tocar fuera. Tarjetas `.kpis.kpis-9`: 5 columnas desde 900 px y 3 entre 600 y 899. Medido antes: `h1` a 197 px a 390 y 7+2 tarjetas a 1280. Todo en e2e.

Skills del repo: accessibility-review, ux-copy, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1934Z-cDJa3LC, sobre dev 50f3b1a) El diseno completo y 8 e2e (5 del diseno y 3 de la revision ciega), en rojo antes del codigo. Desvios por la revision ciega: el `order` lo lleva `.topbar-right` y no la lista (Tab en orden visual, WCAG 2.4.3); la lista abierta mide hasta `60vh` con scroll (telefono apaisado); elegir una seccion cierra aunque sea la actual y deja el foco en el boton; sin regla de modo streamer (ya esconde la `.topbar`). `verificar.sh` VERDE e0fa63602 (1472, 507, 159).

Skills del repo: accessibility-review, ux-copy, testing-strategy, test-driven-development, verification-before-completion.
OMC: plan=— · revisión=2 MEDIUM y 4 LOW (5 arreglados) · verificación=—

## Revision 2026-12-22 sobre 609af3f

(revisor 20261222T1954Z-vgn395c) Aprobar -> `revisado`, sin CRITICAL ni HIGH. `verificar.sh` VERDE 609af3fbe (1472, 514, 166). Hallazgo confirmado, sin arreglar: [bug] LOW `App.jsx:173`, tocar fuera no cierra el menu (idea T16). Descartado: scroll horizontal a 320 px por paneles que la ficha no toca (idea T15).

Skills del repo: accessibility-review, verification-before-completion.
OMC: plan=— · revisión=1 LOW (0 arreglados, confirmado; pasada propia en dos ejes) · verificación=—

## QA 2026-12-22 sobre 5f822dbc

(qa 20261222T2029Z-vpl079i) `aprobado`. `verificar.sh` VERDE 5f822dbc6 (1472, 514, 166). `runserver` con base vacia y con `seed_demo`: `curl` a `/api/overview/` con `until=foo`, `page=-1`, `side=`, filtros vacios, `/api/filters/`, `/api/matches/?page=-1` y `/`: 200. Chunk JS inicial 203,41 -> 203,89 kB (+0,2 %).
Chromium (Playwright, scratchpad), consola limpia: boton visible y lista escondida a 320, 390 y 599 px, sin boton a 600, 899, 900 y 1280; `h1` a 93 px (sembrada) y 147 (vacia) a 390; tarjetas 3+3+3 a 600-899 y 5+4 a 900 y 1280. Teclado a 390: Tab «Saltar al contenido», «Menú» (contorno 2px, `:focus-visible`), Enter abre, Tab «Resumen», Escape cierra con el foco en el boton; `aria-controls` apunta a la `nav`, que abierta se anuncia «Secciones». Contraste: boton 12,92:1, enlaces 5,9:1 y 5,94:1 (activo). Atras con el menu abierto lo cierra; a 568x320 la ultima seccion se alcanza.
Mutaciones (`E2E_CHROMIUM=/usr/bin/google-chrome npx playwright test e2e/navegacion-movil.spec.js` tras `vite build`): sin `botonMenu.current?.focus()` -> 2 rojos; sin `onClick={elegirSeccion}` -> 2 rojos; `kpis-9` con `auto-fit` -> 1 rojo. Restaurado, mismo `index-1_BgH0vF.js`.
Previo a la ficha: a 320 px el Inicio sembrado se desplaza 12 px por «Ataque vs defensa» y «Últimas partidas» (idea T15, WCAG 1.4.10); el LOW de la revision va como idea T16. Sin migracion, parser, numeros nuevos ni pagina nueva. Verificacion (receta 3, pasada propia): criterios 1 a 4 PASS.

Skills del repo: accessibility-review (0 Critical, 0 Major), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia)

## Release 2026-12-22

(release 20261222T2029Z-vpl079i, en el mismo turno que la QA) Ficha recortada; `## PR` arriba. README sin cambios: no cambia nada que el usuario haga fuera de la app.


## Para el humano

(nada)
