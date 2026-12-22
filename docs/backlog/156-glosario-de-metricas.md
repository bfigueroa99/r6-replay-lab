# 156. Glosario de metricas

estado: aprobado
candado: release 2026-12-22T20:03Z
rama: claude/equipo-dev/156-glosario-de-metricas
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-7, WCAG 3.1.3)
archivos: frontend/src/glosario.js, frontend/src/glosario.test.js, frontend/src/pages/Glosario.jsx, frontend/src/App.jsx, frontend/src/titulo.js, frontend/src/titulo.test.js, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Ajustes.jsx, frontend/e2e/glosario.spec.js, frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T1125Z-cS1oMMZ, dev 20261222T1227Z-cV7Yoww, revisor 20261222T1245Z-cXWXyNq, dev 20261222T1532Z-cHyZVjP, revisor 20261222T1934Z-cDJa3LC, qa 20261222T1954Z-vgn395c, release 20261222T1954Z-vgn395c

## PR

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

## Diseno

(arquitecto 20261222T1125Z-cS1oMMZ, sobre dev 95008a6) Filtros duros: pasa (pagina nueva sin endpoint,
textos sacados de `docs/metricas.md`; sin red, dependencias, POST ni datos). Una forma obvia: sin consenso
ni arena. Sin tooltips nuevos (fuera de alcance): un enlace «¿Qué es?» por tarjeta.

**Implementar despues de que #150 se mergee**: comparte `frontend/src/App.jsx` con la rama de la 150 (y con
la 155 cuando se implemente: dos rutas o lineas distintas, merge trivial). No toca `ui.jsx` ni
`styles.css` (ocupados por la 152): usa `.panel`, `.note` y el `dl` sin estilos nuevos.

**Decisiones anotadas:**
- Ocho terminos, con el texto de su fila de `metricas.md` acortado a una linea (no se inventa nada):
  `kst` KST (fila **KST**, `:282`), `apertura` Duelo de apertura (**Duelos de apertura**, `:204`),
  `entry` Entry kill (`:209`), `trade` Muerte tradeada (`:230`), `sin-trade` Muerte sin trade (`:231`),
  `ganada-devuelta` y `perdida-vengada` (**Aperturas limpias, devueltas y vengadas**, `:208`) y `clutch`
  1vX (clutch) (`:283`). Cada uno con `{ id, termino, definicion, fila }`; `fila` es el nombre de la fila
  de `metricas.md` de donde sale, para que un cambio alla se vea aca.
- Enlaces desde el Inicio: las tarjetas `Stat3` «Duelos de apertura», «KST» y «Muertes sin trade» llevan
  `glosario="apertura" | "kst" | "sin-trade"`. `Stat` de `ui.jsx` con `help` no cambia (criterio 3).
- La pagina se enlaza desde **Ajustes** (no hay pie): un panel «Ayuda» al final con «Glosario de
  métricas».
- `/glosario#kst` hace scroll y foco al termino: React Router no lo hace solo.

**Archivos y por que:**
- `frontend/src/glosario.js` (nuevo): `export const GLOSARIO = [...]` (los 8, en ese orden) y
  `entradaDe(id)` (la entrada o `null`). Textos de UI con tildes; claves sin tildes.
- `frontend/src/glosario.test.js` (nuevo): `cada termino tiene definicion de una linea` (no vacia, sin
  `\n`, 160 caracteres o menos), `los ids son unicos y sirven de ancla` (`/^[a-z-]+$/`), `cada entrada
  nombra su fila de metricas.md` y `entradaDe devuelve null con un id que no existe`.
- `frontend/src/pages/Glosario.jsx` (nuevo, lazy como las demas): `h1` «Glosario», una nota de una linea
  («Las definiciones completas, con cada caso borde, están en docs/metricas.md.») y `<dl>` en un `.panel`:
  por entrada `<dt id={id} tabIndex={-1}>{termino}</dt><dd>{definicion}</dd>`. Un `useEffect` sobre
  `location.hash`: si hay `entradaDe(hash.slice(1))`, `scrollIntoView()` y `focus()` de su `dt`.
- `frontend/src/App.jsx`: `const Glosario = lazy(() => import('./pages/Glosario.jsx'))` y `<Route
  path="/glosario" element={<Glosario />} />` antes del `*`. No entra en `LINKS` (la barra ya tiene 10).
- `frontend/src/titulo.js`: `[/^\/glosario$/, 'Glosario']` en `CON_PARAMETRO` (hoy daria «Esa página no
  existe»); `frontend/src/titulo.test.js`: `el glosario tiene su titulo` (`/glosario` y `/glosario/`).
- `frontend/src/pages/Dashboard.jsx`, `Stat3`: prop `glosario`; si viene, bajo el `sub` un `<Link
  className="note" to={`/glosario#${glosario}`} aria-label={`Qué es ${label}`}>¿Qué es?</Link>`.
- `frontend/src/pages/Ajustes.jsx`: panel final `<section className="panel"><h2>Ayuda</h2><Link
  to="/glosario">Glosario de métricas</Link></section>`.
- `frontend/e2e/glosario.spec.js` (nuevo, `vigilarConsola`): `el glosario abre con su titulo y sus
  terminos` (`/glosario`: `h1` «Glosario», 8 `dt`, titulo del documento «Glosario · R6 Replay Lab");
  `desde la tarjeta KST se llega a su definicion` (en `/`, clic en «Qué es KST»: URL `/glosario#kst`, el
  `dt#kst` enfocado y en pantalla); `Ajustes enlaza al glosario`. Consola limpia en los tres.

**Tests:** vitest de `glosario.js` y del titulo; 3 e2e (pagina nueva: entra al e2e, `CLAUDE.md`).

**Orden:** vitest en rojo -> `glosario.js` -> titulo -> `Glosario.jsx` y ruta -> enlaces -> e2e -> `check.sh`.

**Puede romperse:** un e2e que cuente enlaces o paradas de Tab en las tarjetas del Inicio (buscar
`.stat a` y `keyboard.press('Tab')` en `frontend/e2e/`): hay tres enlaces nuevos; esperar por rol, no
ajustar numeros. `metricas.md` no cambia: el glosario no agrega numeros.

**Verificacion manual:** en el Inicio, «¿Qué es?» bajo KST lleva al glosario con KST a la vista; Ajustes
tiene el enlace al glosario.

Skills: no aplica (patron del repo).
Skills del repo: ux-copy (definiciones de una linea, «¿Qué es?» con nombre accesible «Qué es KST»), accessibility-review (WCAG 3.1.3: dl con dt y dd, el ancla enfoca el termino), testing-strategy (textos en vitest, pagina y enlaces en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1227Z-cV7Yoww, sobre dev b2c6660, que ya trae la 150)

Quedo el diseno completo:

- `glosario.js` (nuevo): `GLOSARIO` con los 8 terminos en el orden del diseno (`{ id, termino, definicion, fila }`, textos sacados de su fila de `metricas.md`) y `entradaDe(id)`.
- `glosario.test.js` (nuevo, 6): orden de los 8, una linea de 160 o menos, ids unicos `[a-z-]+`, `fila` presente como `| **<fila>** |` en `docs/metricas.md` (lo lee del disco: si la fila cambia de nombre alla, cae), `entradaDe` con id existente y con `no-existe`, vacio y `undefined`.
- `pages/Glosario.jsx` (nuevo, lazy): `page-head` con `h1` «Glosario» y la nota de `metricas.md`; `Panel` con `<dl>`, cada `dt` con `id` y `tabIndex={-1}`; un efecto sobre `hash` y `location.key` hace `scrollIntoView` y `focus` del termino.
- `App.jsx`: la ruta `/glosario` (fuera de `LINKS`). `titulo.js`: `Glosario` en `CON_PARAMETRO`; `titulo.test.js`: `el glosario tiene su titulo`.
- `Dashboard.jsx`: `Stat3` con prop `glosario` -> «¿Qué es?» (`aria-label` «Qué es <label>») en Duelos de apertura, KST y Muertes sin trade. `Ajustes.jsx`: panel «Ayuda» con «Glosario de métricas».
- `e2e/glosario.spec.js` (nuevo, 5, consola limpia): la pagina con su `h1`, 8 `dt`/`dd` y titulo; desde «Qué es KST» a `/glosario#kst` con el termino enfocado y en pantalla; apertura y sin trade enlazan (y sin trade enfoca); Ajustes enlaza; un ancla mal escrita (`#%E0`) no rompe la pagina.

Desvios del diseno: (1) el hash no se decodifica (los ids son `[a-z-]+`; con `decodeURIComponent`, `/glosario#%E0` dejaba la pagina en blanco: hallazgo de la revision ciega, e2e en rojo visto y despues verde); (2) un e2e mas (las otras dos tarjetas) y el del ancla; (3) sin `className` en el `dl`: el diseno no toca `styles.css`.

TDD: `npx vitest run src/glosario.test.js src/titulo.test.js` en rojo antes del codigo («Failed to load url ./glosario.js»; el titulo daba «Esa página no existe · R6 Replay Lab»), despues 13 en verde.

Revision ciega (eje de estandares, `revision.md`; subagente con el archivo de `omc-code-reviewer`): aprobar, 1 MEDIUM y 2 LOW, los 3 corregidos: el `decodeURIComponent` que lanzaba con un hash mal codificado; «la ganás ... vos» en voseo (la UI tutea: «Cambia alguno o usa Limpiar»; solo Comparar vosea); la X del 1vX, que ahora sigue `metricas.md:283` (tus bajas desde que quedaste solo mas los rivales vivos al final) y no la de `clutch_vs`.

Para el Revisor: `metricas.md` no cambia (el glosario no agrega numeros); la nota de la pagina nombra `docs/metricas.md` como texto, sin enlace (la app no sirve el repo).

Verificacion: `verificar.sh` VERDE 89e06aaf2 en 288s (1472 tests backend, 500 vitest, 140 e2e).

Verificar en el PC: en el Inicio, «¿Qué es?» bajo KST lleva al glosario con KST a la vista; Ajustes tiene «Glosario de métricas» en Ayuda.

Skills: no aplica (patron del repo).
Skills del repo: ux-copy (definiciones de una linea en el tuteo de la UI; «¿Qué es?» con nombre accesible «Qué es KST», que contiene el texto visible), accessibility-review (WCAG 3.1.3: `dl` con `dt` y `dd`, el ancla enfoca el termino), testing-strategy (textos y filas en vitest, pagina, enlaces y foco en e2e), test-driven-development (rojo visto en vitest y en el e2e del ancla), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=1 MEDIUM y 2 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre aa96de0

(revisor 20261222T1245Z-cXWXyNq; la rama ya contenia `origin/dev` b2c6660)

Veredicto: corregir -> `con hallazgos` (por el HIGH del eje de intencion: el criterio 3 no se cumple en el panel «Aperturas que pesan»).

Partida en verde: `verificar.sh` VERDE aa96de054 en 214s (1472 tests backend, 500 vitest, 140 e2e).

Revision a ciegas en dos ejes (`revision.md`; diff de ~256 lineas), cada uno con un subagente que siguio el archivo de `omc-code-reviewer` (el tipo no existe en la sesion): estandares, aprobar con 1 MEDIUM y 3 LOW; intencion, corregir con 1 HIGH, 1 MEDIUM y 3 LOW. Sin seguridad: solo frontend, sin POST, red ni dependencias.

Confirmados por el lider:
- [intencion] HIGH `frontend/src/pages/Dashboard.jsx:115`: el panel «Aperturas que pesan» del Inicio usa «Ganada devuelta» y «Perdida vengada» (`aperturasTrade.js:9-10`), tiene `hint` pero no `help` y no enlaza al glosario. Ninguna tarjeta ni panel de la app lleva a `#ganada-devuelta` ni a `#perdida-vengada`, y son dos de los terminos que nombra «Que gana». El criterio 3 pide que lo que usa un termino del glosario sin `help` enlace a su entrada. Arreglo: un «¿Qué es?» en el `right` del `Panel` (a `/glosario#ganada-devuelta`, cuya entrada esta junto a la vengada) y una linea de e2e que lo siga.
- [intencion] MEDIUM `frontend/src/pages/MatchDetail.jsx:164-175`: en el detalle de partida las `Mini` «Duelos de apertura», «KST» y «Muertes sin trade» usan terminos del glosario sin `help` ni enlace (`Mini`, `:546`, no admite ninguno). Arreglo: la misma prop `glosario` que `Stat3`, o anotar en `## Implementacion` que el alcance quedo en el Inicio.
- [intencion] LOW `frontend/src/glosario.js:41` (`sin-trade`): «Es la muerte que más rondas pierde» compara con otras muertes; la fila (`metricas.md:231`) dice «Es la muerte que realmente pierde rondas». El criterio 1 pide no inventar. Arreglo: el texto de la fila.
- [intencion] LOW `frontend/src/glosario.js:21` (`apertura`): «cuando estuviste en ella» se puede leer como «en la ronda»; la fila (`metricas.md:204`) dice «estuviste en el primer contacto». Arreglo: «…, si estuviste en ese primer contacto: …».
- [estilo] LOW `frontend/src/glosario.js:58`: espacio al final de `definicion: ` (entrada `clutch`). Arreglo: quitarlo.
- [estandares] LOW `frontend/src/pages/Dashboard.jsx` (`Stat3`) y `frontend/src/pages/Glosario.jsx:37-44`: «¿Qué es?» con `.note` se ve igual que el `sub` gris (`styles.css:30` quita color y subrayado a todo `a`), y el `dl` sin estilos no distingue `dt` de `dd`. Bajado de MEDIUM: los enlaces sin clase ya son el patron de la app (`Datos.jsx:255`, `Duelos.jsx:266`, `Jugador.jsx:209`) y el diseno pidio no tocar `styles.css` (ocupado por la 152). Arreglo, cuando `styles.css` se libere: subrayar `.stat a.note` y una regla minima para `dt`.
- [estandares] LOW `frontend/src/pages/Glosario.jsx:31`: la nota manda a `docs/metricas.md`, que quien usa la Release no tiene. Decision del diseno; queda anotado.

Ficha: criterio 1 cubierto (vitest de una linea, 160 caracteres y fila presente), salvo `sin-trade` (LOW); criterio 2 cubierto (`/glosario` con `dl`, enlazada desde Ajustes, e2e); criterio 3 cubierto en las tres `Stat3` del Inicio, falla en «Aperturas que pesan» (HIGH) y en las `Mini` del detalle (MEDIUM); criterio 4 cubierto (e2e de la pagina, del enlace KST con foco y consola limpia). Diff dentro de `archivos:`; sin `console.log`; identificadores sin tildes, UI con tildes.

Skills del repo: omc (receta 2 en dos ejes; 1 HIGH, 1 MEDIUM y 5 LOW confirmados), accessibility-review (WCAG 3.1.3: entradas sin camino desde su panel), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=1 HIGH, 1 MEDIUM y 5 LOW (0 arreglados, confirmados) · verificación=—

## Arreglo de hallazgos 2026-12-22

(dev 20261222T1532Z-cHyZVjP, turno de la rotacion de loops; la rama con `origin/dev` 7e8fc15 fusionado, que trae la 151 y la 152)

Los de la revision del 2026-12-22 sobre aa96de0:
- HIGH «Aperturas que pesan» sin camino al glosario: el `Panel` lleva en su `right` un «¿Qué es?» a `/glosario#ganada-devuelta` (`aria-label` «Qué es una apertura devuelta o vengada»; la vengada va pegada a la devuelta en el glosario).
- MEDIUM `Mini` del detalle sin enlace: `Mini` acepta `glosario`, como `Stat3`; «Duelos de apertura», «KST» y «Muertes sin trade» enlazan a `#apertura`, `#kst` y `#sin-trade`.
- LOW `sin-trade` y LOW `apertura`: el texto de su fila de `metricas.md` («Es la muerte que realmente pierde rondas»; «si estuviste en ese primer contacto»).
- LOW espacio de mas en `clutch`: quitado.
- LOW «¿Qué es?» igual que el texto gris y `dl` sin estilos: con `styles.css` libre (la 152 ya esta en dev), `a.note` va subrayado y `dl dt` en negrita con su `dd` en gris.
- LOW la nota que manda a `docs/metricas.md`: queda como la decidio el diseno.

Desvio: al fusionar dev, el e2e de la 151 (`objetivos-de-toque.spec.js`) cayo en `/` y el detalle por los «¿Qué es?» (15-18 px de alto): `a.note` tambien lleva `inline-flex` y `min-height: 24px`, como `td a`. `archivos:` suma `frontend/src/pages/MatchDetail.jsx` y `frontend/src/styles.css`.

Tests: e2e nuevos «el panel Aperturas que pesan enlaza a la apertura devuelta» y «el detalle de partida enlaza apertura, KST y sin trade al glosario», los dos en rojo antes del codigo (`locator.click: Test timeout` y «element(s) not found»), despues en verde, con los 6 de `objetivos-de-toque.spec.js`.

Revision ciega (eje de estandares, `revision.md`, subagente general con el archivo de `omc-code-reviewer`): aprobar, 2 LOW; arreglado el del comentario de `Glosario.jsx`. Queda el LOW de la duplicacion del «¿Qué es?» entre `Mini` y `Stat3` (sacar un `EnlaceGlosario` a `ui.jsx` si cambia el texto).

Verificacion: `verificar.sh` VERDE 75c87a83b en 303s (1472 tests backend, 514 vitest, 158 e2e); se repite sobre el commit con el comentario.

Verificar en el PC: Inicio y detalle de una partida: el «¿Qué es?» de las tarjetas y del panel Aperturas que pesan abre el glosario en su termino.

Skills: no aplica (patron del repo: el `Stat3` de la misma ficha). `modern-web-guidance` no se leyo en este arreglo: se siguio la revision.
Skills del repo: test-driven-development (rojo visto en los dos e2e nuevos), accessibility-review (WCAG 3.1.3 y 2.5.8 en los enlaces nuevos), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=2 LOW (1 arreglado) · verificación=—

## Revision 2026-12-22 sobre db500a6

(revisor 20261222T1934Z-cDJa3LC, turno de la rotacion de loops; segunda pasada; la rama con `origin/dev` 50f3b1a fusionado)

Veredicto: aprobar -> `revisado` (sin CRITICAL ni HIGH; los hallazgos de la revision sobre aa96de0 estan arreglados).

Partida en verde: `verificar.sh` VERDE db500a6cd en 265s (1472 tests backend, 514 vitest, 158 e2e).

Revision a ciegas en dos ejes (`revision.md`; diff de ~309 lineas), cada uno con un subagente que siguio el archivo de `omc-code-reviewer` (el tipo no existe en la sesion): estandares, aprobar sin hallazgos; intencion, aprobar con 1 MEDIUM y 1 LOW. Sin seguridad: solo frontend, sin POST, red ni dependencias.

Confirmados por el lider:
- [intencion] MEDIUM `frontend/src/pages/Jugador.jsx:166`: la tarjeta «Aperturas» del panel «Sus números» del perfil de un jugador usa el termino del glosario (`opening_winrate`, `opening_kills-opening_deaths`), no tiene `help` y no enlaza a `/glosario#apertura`. Arreglo: el mismo «¿Qué es?» de `Stat3` y `Mini` (`aria-label` «Qué es Aperturas») y una linea de e2e. No bloquea: el termino ya tiene camino desde el Inicio y el detalle.
- [intencion] LOW `frontend/src/pages/Dashboard.jsx:117-123`: «Aperturas que pesan» tiene `hint` y ahora tambien el enlace, y el criterio 3 dice que lo que tiene ayuda sigue igual. Se deja: el `hint` no define «devuelta» ni «vengada», y el enlace lo pidio la revision anterior (HIGH). Sin arreglo.

Descartado: los selectores globales nuevos (`a.note`, `dl dt`, `dl dd`) no tocan nada mas: no hay otro `a.note` ni otro `dl` en `frontend/src` (grep).

Ficha: criterio 1 cubierto (8 definiciones contra sus filas de `metricas.md`, vitest 13/13 visto por los dos ejes); criterio 2 cubierto (`/glosario` con `dl`, enlazada desde Ajustes, e2e); criterio 3 cubierto en las `Stat3` del Inicio, «Aperturas que pesan» y las `Mini` del detalle, salvo la tarjeta del perfil (MEDIUM); criterio 4 cubierto (e2e con foco, en pantalla y consola limpia). Diff dentro de `archivos:`; sin `console.log`; identificadores sin tildes, UI con tildes.

Skills del repo: omc (receta 2 en dos ejes; 1 MEDIUM y 1 LOW confirmados), accessibility-review (WCAG 3.1.3), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=1 MEDIUM y 1 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre 033a7cd

(qa 20261222T1954Z-vgn395c, contexto nuevo; la rama ya contiene `origin/dev` 50f3b1a)

Veredicto: `aprobado`. Los cuatro criterios se cumplen ejercitando la app; ningun Critical ni Major de accesibilidad.

- `check.sh`: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --` -> `VERDE 033a7cd6b en 258s: 1472 tests backend, 514 vitest, 158 e2e`.
- Chunk inicial: `npx vite build` en la rama `index-*.js` 203.41 kB (gzip 67.10) contra 202.96 kB (66.93) en `origin/dev` 50f3b1a: +0,2 %. `Glosario-*.js` va aparte (2.31 kB, lazy).
- Servidores: dos `runserver --noreload` con `SQLITE_PATH` en el scratchpad, uno con base vacia (`migrate`) y otro sembrado con `build_dataset(matches=6, rounds_per_match=6)` de `factories.py`. `curl` en los dos: `/glosario`, `/glosario/`, `/glosario#kst`, `/glosario?x=%00`, `/ajustes` y `/` -> 200 (la SPA); `/api/overview/` con `until=foo`, `page=-1`, `map=&operator=` y `player=rival` -> 200 con el mismo JSON que sin parametros; `/api/matches/1/` 200 sembrada y 404 vacia; `/api/matches/999/` 404. Sin endpoint nuevo: la ficha no toca el backend.
- Accesibilidad (skill `accessibility-review`, Chromium headless de Playwright con un script en el scratchpad, en las dos bases y consola limpia): `/glosario` con un `h1`, titulo «Glosario · R6 Replay Lab», `dl` con solo `dt`/`dd` (8 y 8); contraste medido: `dt` 14.17, `dd` 5.71, nota 6.45; a 320 px sin scroll horizontal. Inicio sembrado: 4 «¿Qué es?» con rol `link` y nombre «Qué es Duelos de apertura», «Qué es KST», «Qué es Muertes sin trade», «Qué es una apertura devuelta o vengada» (contienen el texto visible, WCAG 2.5.3), 52x24 px (2.5.8), subrayados, contraste 5.21 y 5.71 a 12 px. Teclado: 20 Tab llegan a «Qué es KST» con foco visible (`outline` 2px), Enter -> `/glosario#kst` con `dt#kst` enfocado y en pantalla (top 199 de 900); atras y el mismo enlace otra vez vuelve a enfocar `#kst`. Detalle `/partidas/1`: 3 «¿Qué es?» de 52x24, contraste 5.21; «Qué es Muertes sin trade» -> `#sin-trade` enfocado. Ajustes: `h2` «Ayuda» y el enlace «Glosario de métricas» en las dos bases. Anclas raras (`#nada`, `#%E0`, `#KST`, `#`): la pagina sigue con su `h1` y el foco no se mueve. Base vacia: el Inicio muestra el estado vacio sin «¿Qué es?»; el glosario queda a un clic desde Ajustes.
- Textos (criterio 1): las 8 definiciones leidas contra sus filas de `docs/metricas.md` (`:204`, `:208`, `:209`, `:230`, `:231`, `:282`, `:283`); ninguna agrega una regla que la fila no diga.
- `validate-data`: no aplica (no agrega ni cambia numeros; `metricas.md` sin cambios).
- Mutacion: (1) `fila: 'Muertes sin trade'` -> cae `cada entrada nombra su fila de metricas.md`; (2) un `\n` en la definicion de `perdida-vengada` -> cae `cada termino tiene definicion de una linea`; (3) sin la linea de `/glosario` en `titulo.js` -> cae `el glosario tiene su titulo`; (4) sin el `focus()` de `Glosario.jsx` (con `vite build`) -> caen `desde la tarjeta KST se llega a su definicion` y los otros tres que esperan el foco (`toBeFocused`). Restaurado: `npx playwright test e2e/glosario.spec.js` 7 passed.
- `design-critique` (pagina nueva, no frena): la pagina es una lista sobria y legible; lo que falta va a `ALCANCE.md`: tres terminos (Entry kill, Muerte tradeada, 1vX) no tienen ningun «¿Qué es?» que lleve a ellos, y la tarjeta «Aperturas» del perfil de un jugador (`Jugador.jsx:166`, el MEDIUM de la segunda revision) tampoco enlaza. El diseno limito los enlaces al Inicio; la revision los extendio al panel y al detalle.

Para repetirlo: `SQLITE_PATH=<tmp>/s.sqlite3 R6_ENV_FILE=<tmp>/env python3 backend/manage.py migrate`, sembrar con `tests.factories.build_dataset()` desde un `django.setup()` con `sys.path` en `backend/`, `python3 backend/manage.py runserver 127.0.0.1:8761 --noreload` y abrir `/`, `/partidas/1`, `/ajustes` y `/glosario#kst`.

Skills del repo: accessibility-review (0 Critical, 0 Major; contraste 5.21 minimo, 24 px, foco al termino), design-critique (2 ideas a `ALCANCE.md`), verification-before-completion (verde a la vista en este turno), validate-data (no aplica: sin numeros nuevos). Hallazgos por severidad: ninguno que frene; valores recalculados: no aplica.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia: criterios 1, 2 y 4 VERIFIED; 3 VERIFIED en el alcance del diseno, con el perfil de jugador fuera)

## Para el humano

(nada)
