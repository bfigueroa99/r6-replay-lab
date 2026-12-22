# 154. Estado vacio claro y cifras con referencia

estado: en curso 2026-12-22
candado: dev 2026-12-22T02:50Z
rama: claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-6 y R6-8)
archivos: frontend/src/tonoKpi.js, frontend/src/tonoKpi.test.js, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Duelos.jsx, frontend/src/components/ui.jsx, frontend/e2e/humo.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0159Z-ciYoKui, dev 20261222T0249Z-c94dc9R

## PR

## Que gana quien usa la app

Quien abre la app por primera vez entiende que es `MatchReplay` y donde se
cambia, sin dos botones casi iguales; y una cifra en rojo o verde dice desde
que valor es buena o mala, no solo con el color.

## Criterios de aceptacion

- [ ] `EmptyState` (`ui.jsx`): el titulo es `h1` (la pagina vacia hoy no
      tiene ninguno) y el texto explica "MatchReplay: la carpeta donde Siege
      guarda tus partidas (se detecta sola; puedes cambiarla en Ajustes)" con
      enlace a Ajustes.
- [ ] Un solo texto para la accion de importar en la pagina vacia: el boton
      central y el de la cabecera dicen lo mismo, o el central dice que hace
      distinto (decision de ux-copy anotada).
- [ ] Toda tarjeta `Stat` con `tone` de color muestra tambien la
      referencia (el umbral que decide el color) o una marca ▲/▼ que no
      dependa del color (WCAG 1.4.1); vitest de la regla si es logica.
- [ ] e2e: base vacia muestra un `h1` y el enlace a Ajustes; sobre
      `seed_demo`, cada tarjeta con color tiene su referencia o marca.

## Fuera de alcance

- Glosario y ayudas de cada metrica (ficha 156).
- Cambiar los umbrales de color.

## Diseno

(arquitecto 20261222T0159Z-ciYoKui, sobre dev c6a94dd) Filtros duros: pasa (solo frontend: textos,
un encabezado y una marca; sin red, dependencias, POST ni migracion; no cambia umbrales). Una forma
obvia: sin consenso ni arena. No pisa archivos de las ramas abiertas (109, 140, 142 y 148 no tocan
`ui.jsx`, `Dashboard.jsx`, `Duelos.jsx` ni `importacion.js`) y no hace falta CSS nuevo: la marca
hereda el color de `.stat.good .value` / `.stat.bad .value` y el texto para lector usa la clase
`.solo-lector` que ya existe (`styles.css:36`).

**Decisiones anotadas:**
- Criterio 2 (ux-copy): el boton central dice **"Importar replays"**, lo mismo que el de la cabecera
  (`importacion.js:15`). Es la misma accion, y dos nombres casi iguales hacian dudar si eran dos
  cosas. Mientras importa, "Importando…" (con elipsis, como el resto de la UI).
- Criterio 3: va la **marca ▲/▼** dentro del valor, y la referencia en un texto para lector de
  pantalla y en el `title` de la tarjeta. El `sub` visible no cambia (lo afirman e2e con numeros del
  seed) y la tarjeta no crece.
- Tarjetas con color hoy: las 8 `Stat3` del Inicio (`Dashboard.jsx:79-90` y "Partidas ganadas",
  `:353`), "Ganados" de Duelos (`Duelos.jsx:138`) y "Balance" de Jugador (`Jugador.jsx:128`).
  Balance ya lleva el signo `+`/`-` a la vista, que no depende del color: queda como esta. `Stat` de
  `ui.jsx` acepta `tone` pero nadie lo pasa: no se toca.

**Archivos y por que:**

- `frontend/src/tonoKpi.js` (nuevo), logica pura, con los umbrales que hoy estan en linea (no
  cambian):
  - `tonoKpi(valor, { alto, bajo })` -> `{ tono: 'good' | 'bad' | '', marca: '▲' | '▼' | '' }`:
    `valor >= alto` es good/▲, `valor <= bajo` es bad/▼, nulo o en medio es `''`.
  - `textoReferencia({ alto, bajo }, formato)` -> `"verde desde 55 %, rojo hasta 42 %"` con
    `formato` para la unidad (`pct` o dos decimales).
  - `UMBRAL_INICIO = { alto: 55, bajo: 42 }` (el de `Stat3`) y `UMBRAL_DUELOS = { alto: 50, bajo:
    40 }` (el de Duelos).
- `frontend/src/tonoKpi.test.js`: 55 da good/▲ y 54.9 nada; 42 da bad/▼ y 42.1 nada; nulo nada;
  Duelos 50/40; `textoReferencia` en % y en decimales.
- `frontend/src/pages/Dashboard.jsx`, `Stat3`: el tono sale de `tonoKpi(value_, UMBRAL_INICIO)`.
  Prop nueva `referencia` (texto ya en la unidad de la tarjeta): con marca, el valor es
  `{value}<span aria-hidden="true"> {marca}</span><span className="solo-lector"> ({referencia})</span>`
  y la tarjeta lleva `title={referencia}`. Referencias por tarjeta, de los mismos factores que hoy
  normalizan `value_`: Rondas ganadas, Headshots, Duelos de apertura, KST, Sobrevives y Partidas
  ganadas "verde desde 55 %, rojo hasta 42 %"; K/D (`*50`) "verde desde 1.10, rojo hasta 0.84";
  KPR (`*60`) "verde desde 0.92, rojo hasta 0.70". Las de `value_={null}` no cambian.
- `frontend/src/pages/Duelos.jsx:138`: "Ganados" usa `tonoKpi(base, UMBRAL_DUELOS)` con la misma
  marca, texto para lector y `title` ("verde desde 50 %, rojo hasta 40 %").
- `frontend/src/components/ui.jsx`, `EmptyState`: `h2` -> `h1` (la pagina vacia no tiene otro). El
  texto: "Todavía no hay replays importados" de titulo; el parrafo pasa a "La app lee tus partidas
  de `MatchReplay`, la carpeta donde Siege guarda los replays. Se detecta sola; si usas otra, la
  cambias en <Link to="/ajustes">Ajustes</Link>. Con la importación automática prendida, cada
  partida nueva entra sola al terminar." y la nota "¿No aparece nada?…" se va (el enlace ya esta en
  el parrafo). Boton: "Importar replays" / "Importando…". El `.empty-state` de `ui.jsx:320` (partida o
  jugador que no existe) y el de `App.jsx:239` no se tocan.
- `frontend/e2e/humo.spec.js`, dos tests nuevos:
  - `el Inicio vacio dice que es MatchReplay y donde se cambia`: `page.route('**/api/overview/**')`
    responde lo real con `overall.rounds = 0` (leer con `route.fetch()`, cambiar y `fulfill`);
    `goto('/')`: un `h1` "Todavía no hay replays importados", un enlace a `/ajustes`, el texto
    `MatchReplay`, un boton "Importar replays" y no otro con "ahora"; consola limpia.
  - `cada tarjeta con color dice su referencia sin depender del color`: sobre `seed_demo`, en `/` y en
    `/duelos`, cada `.stat.good` y `.stat.bad` contiene ▲ o ▼ en `.value` y un `.solo-lector` que
    empieza con " (verde desde"; consola limpia.

**Tests:** vitest de la regla; los dos e2e. Sin backend.

**Orden:** vitest en rojo -> `tonoKpi.js` -> `Stat3` y Duelos -> `EmptyState` -> e2e -> `check.sh`.

**Puede romperse:** un e2e que lea el texto exacto de `.stat .value` en el Inicio o en Duelos
(`git grep "stat.*value\|\.value')" frontend/e2e`): con la marca, `toHaveText` de una tarjeta con
color pasa a tener " ▲" y el texto para lector; ajustar a `toContainText` o leer el valor sin la
marca, sin cambiar el numero. `accesibilidad.spec.js` cuenta encabezados: un `h1` mas en la pagina
vacia es lo que pide el criterio.

**Verificacion manual:** con la base vacia (carpeta de replays sin `.rec`), el Inicio muestra el
`h1`, el parrafo con `MatchReplay` y el enlace a Ajustes; con la base real, las tarjetas en verde o
rojo llevan ▲/▼ y al pasar el mouse dicen desde cuanto.

Skills: no aplica (patron del repo).
Skills del repo: ux-copy (un solo nombre para importar; el parrafo explica que es MatchReplay y donde se cambia), accessibility-review (WCAG 1.4.1: marca y texto ademas del color; un h1 por pagina), testing-strategy (regla en vitest, pagina vacia y tarjetas en e2e).
OMC: plan=— · revisión=— · verificación=—

## Para el humano

(nada)
