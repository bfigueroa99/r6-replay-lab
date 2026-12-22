# 156. Glosario de metricas

estado: en curso 2026-12-22
candado: dev 2026-12-22 12:27
rama: claude/equipo-dev/156-glosario-de-metricas
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-7, WCAG 3.1.3)
archivos: frontend/src/glosario.js, frontend/src/glosario.test.js, frontend/src/pages/Glosario.jsx, frontend/src/App.jsx, frontend/src/titulo.js, frontend/src/titulo.test.js, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Ajustes.jsx, frontend/e2e/glosario.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T1125Z-cS1oMMZ, dev 20261222T1227Z-cV7Yoww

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

## Para el humano

(nada)
