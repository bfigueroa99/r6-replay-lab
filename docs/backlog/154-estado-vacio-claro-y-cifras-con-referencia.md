# 154. Estado vacio claro y cifras con referencia

estado: aprobado
candado: -
rama: claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-6 y R6-8)
archivos: frontend/src/tonoKpi.js, frontend/src/tonoKpi.test.js, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Duelos.jsx, frontend/src/components/ui.jsx, frontend/e2e/humo.spec.js, frontend/src/styles.css, docs/metricas.md
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0159Z-ciYoKui, dev 20261222T0249Z-c94dc9R, revisor 20261222T0302Z-c6mrFb2, qa 20261222T1125Z-cS1oMMZ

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

## Implementacion

(dev 20261222T0249Z-c94dc9R, sobre dev c434891)

Quedo el diseno completo:

- `tonoKpi.js` (nuevo): `tonoKpi(valor, { alto, bajo })` -> `{ tono, marca }` con los umbrales de
  siempre (`UMBRAL_INICIO` 55/42, `UMBRAL_DUELOS` 50/40); `textoReferencia` en `%` o en dos decimales,
  con `menosEsMejor`; `REFERENCIAS_INICIO` y `REFERENCIA_DUELOS` ya armadas. Vitest: 8 tests.
- `Dashboard.jsx`, `Stat3`: el tono sale de `tonoKpi`; con color, el valor lleva
  `<span aria-hidden> ▲|▼</span>` y `<span className="solo-lector"> (referencia)</span>`, y la
  tarjeta `title={referencia}`. Las 9 tarjetas con color tienen su referencia.
- `Duelos.jsx`: "Ganados" con la misma marca, texto para lector y `title` (50/40).
- `ui.jsx`, `EmptyState`: `h1`, el parrafo que dice que es `MatchReplay`, que se detecta sola y que
  se cambia en Ajustes (enlace); el boton dice "Importar replays", como el de la cabecera.
- `humo.spec.js`: «el Inicio vacio dice que es MatchReplay y donde se cambia» (vacia `overall.rounds`
  de `/api/overview/` con `route.fetch`) y «cada tarjeta con color dice su referencia sin depender
  del color» (en `/` y `/duelos`, exige al menos una); «el Resumen muestra tus partidas» afirma ahora
  el valor con la marca y la referencia.
- `docs/metricas.md`: fila **Color de las tarjetas** con los umbrales en cada unidad.

Desvios del diseno:
- La tarjeta «Muertes sin trade» (`Dashboard.jsx`, `value_ = 100 - sin trade`) tambien tiene color y
  el diseno no la listaba: lleva la referencia al reves («verde hasta 45%, rojo desde 58%»).
- `styles.css`: `.empty-state h1` con el color y el tamano del `h2` que reemplaza (sin eso el titulo
  cambiaba de color y de tamano). Fuera de `archivos:`; una linea junto a `.empty-state h2`.
- "Importando..." con tres puntos, como `etiquetaImportacion` de la cabecera (el diseno decia «…»).
- La referencia escribe `55%` sin espacio, como `pct` (pedido de la revision ciega).

TDD: `npx vitest run src/tonoKpi.test.js` en rojo antes del codigo (`Failed to load url
./tonoKpi.js`), despues 7 y, con las referencias exportadas, 8 en verde.

Revision ciega (eje de estandares, `revision.md`, fallback del agente `omc-code-reviewer`):
corregir, 2 MEDIUM y 4 LOW. Corregidos: los umbrales sin fila en `metricas.md` (MEDIUM), las
conversiones `/50`, `/60` y `100 -` sin test (LOW: `REFERENCIAS_INICIO` con su vitest) y `55 %`
contra `55%` (LOW). Sin corregir, a proposito: el color se decide con el valor sin redondear (un
54.7 se ve `55%` sin color; cambiarlo mueve los umbrales, fuera de alcance; queda dicho en la fila
de `metricas.md`); el sub «referencia sólida: 0.8» de KPR, de antes de la ficha; ▲ en «Muertes sin
trade» significa «bien» y no «alto» (marca del diseno; el texto para lector lo aclara).

Verificacion: `verificar.sh` VERDE 6b1b63173 en 198s (1463 tests backend, 486 vitest, 131 e2e).

Skills: modern-web-guidance (`guides/accessibility/accessibility.md`: texto oculto para lector en vez
de `title` como nombre, encabezados en orden, color con alternativa).
Skills del repo: test-driven-development (rojo visto en vitest), ux-copy (un solo nombre para
importar; el parrafo dice que es MatchReplay y donde se cambia, con el tuteo del resto de la UI),
accessibility-review (marca y texto ademas del color, WCAG 1.4.1; un h1 en la pagina vacia),
verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=2 MEDIUM y 4 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre ad5b02b

(revisor 20261222T0302Z-c6mrFb2; la rama con `origin/dev` e859cd0 fusionado, sin conflicto)

Veredicto: aprobar -> `revisado`.

Partida en verde: `verificar.sh` VERDE ad5b02b0f en 234s (1472 tests backend, 493 vitest, 132 e2e).

Revision a ciegas sobre `git diff origin/dev...HEAD -- . ':(exclude)docs/backlog'` (8 archivos), en
dos ejes (el tipo `omc-code-reviewer` no existe en la sesion: subagentes con su archivo de agente).
Estandares: aprobar, 2 LOW. Intencion (contra Que gana, Criterios y Fuera de alcance): corregir por un
MEDIUM, que el lider rebaja (abajo). Seguridad: no aplica (solo frontend, sin POST, red ni
dependencias). Los subagentes corrieron `tonoKpi.test.js` (8 OK).

Confirmados por el lider (leidos en el codigo):
- [regla] LOW (el eje de intencion lo dio MEDIUM) `frontend/src/pages/Jugador.jsx:128`: «Balance» se
  pinta verde o rojo sin ▲/▼. No falla WCAG 1.4.1: el valor ya lleva el signo `+`/`-` a la vista y en
  0 queda sin color, asi que el color nunca es la unica senal; el diseno lo decidio y lo anoto. Si se
  quiere uniformar: `tonoKpi` con la marca y una ruta `/jugadores/...` en el e2e.
- [bug] LOW `frontend/src/tonoKpi.js:45-46` y `Dashboard.jsx:386`: el color se decide sin redondear; un
  winrate de 54.7 se ve «55%» sin color junto a «verde desde 55%» (igual KPR 0.915 -> «0.92»). Esta
  documentado en `metricas.md` (fila **Color de las tarjetas**); los umbrales no cambian.
- [test] LOW `frontend/e2e/humo.spec.js:1397`: en `seed_demo` todas las tarjetas con color son verdes;
  el camino rojo (▼ y su `title`) solo lo cubre el vitest. Arreglo: un caso con `page.route` que
  fuerce una tarjeta roja.
- [test] LOW `frontend/e2e/humo.spec.js:1373`: el Inicio vacio se simula con `page.route`
  (`rounds: 0`), no con una base vacia; cubre el `h1` y el enlace.

Positivo (estandares): en Duelos, un `base` nulo antes quedaba rojo (`null <= 40`); `tonoKpi` lo deja
sin tono.

Ficha: los 4 criterios cubiertos (`h1` y enlace a Ajustes en `EmptyState`; «Importar replays» en los
dos botones; ▲/▼ y referencia en las tarjetas del Inicio y de Duelos, «Balance» con su signo, vitest
de la regla; e2e del vacio y de las tarjetas con color sobre `seed_demo`). Umbrales sin cambio
(55/42 y 50/40, mismos factores). Fuera de alcance respetado. Identificadores sin tildes, UI con
tildes, sin `print` ni `console.log`.

Skills del repo: omc (receta 2: estandares e intencion a ciegas; 4 LOW confirmados, 1 MEDIUM rebajado), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=4 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre 46e1f29

(qa 20261222T1125Z-cS1oMMZ; la rama ya contiene `origin/dev` e859cd0)

Veredicto: todos los criterios se cumplen -> `aprobado`.

- Puerta: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --` -> salida 0, `VERDE 46e1f29a2 en 209s: 1472 tests backend, 493 vitest, 132 e2e`.
- Chunk inicial (`npx vite build`): `index-*.js` 201440 B contra 200495 B en `origin/dev` (+945 B, +0.47 %).
- Mutacion (`npx vitest run src/tonoKpi.test.js`, cada cambio revertido): `valor >= alto` -> `>`: 2 fallan; `valor <= bajo` -> `<`: 2 fallan; KPR `/ 60` -> `/ 50`: 1 falla; `menosEsMejor` invertido: 2 fallan.
- Base vacia (`SQLITE_PATH`, `DATA_DIR` y `R6_ENV_FILE` en el scratchpad, `migrate`, `runserver 127.0.0.1:8765`), Chromium con Playwright: un `h1` «Todavía no hay replays importados»; el parrafo nombra `MatchReplay` y enlaza a `/ajustes`; los dos botones dicen «Importar replays»; el enlace del texto se alcanza con Tab (12 pulsaciones) y Enter lleva a `/ajustes`; contraste del parrafo y del enlace 6.45:1; consola limpia. `curl` a `/api/overview/`, `/api/overview/?until=foo` y `/api/duels/`: 200.
- Base sembrada (`manage.py seed_demo`): en `/`, 9 tarjetas con color (2 verdes, 7 rojas), cada una con ▲/▼ `aria-hidden`, `.solo-lector` y `title` con su referencia (pct 55/42, K/D 1.10/0.84, KPR 0.92/0.70, Muertes sin trade «verde hasta 45%, rojo desde 58%»); en `/duelos`, «Ganados» 36% ▼ con 50/40. Nombre accesible: «Rondas ganadas 40% (verde desde 55%, rojo hasta 42%) 116 de 203». Contraste del valor: 6.01:1 verde, 4.55:1 rojo (AA). Camino rojo forzado con `page.route` sobre `/api/overview/`: 8 tarjetas `.bad`, todas con ▼, referencia y `title`. Consola limpia. Esto cubre el LOW de la revision sobre el camino rojo (en esta base el seed ya da tarjetas rojas).
- validate-data (fila **Color de las tarjetas** de `metricas.md`): SQL a mano sobre la base sembrada (rondas `is_me` de partidas no excluidas) da 203 rondas, 116 ganadas -> 57.1 %, y 99 bajas / 173 muertes -> 0.57; la API da `winrate` 57.1 y `kd` 0.57. 57.1 >= 55 -> ▲ verde; 0.57 x 50 = 28.5 <= 42 -> ▼ rojo, como la UI. Umbrales convertidos: 55/50 = 1.10, 42/50 = 0.84, 55/60 = 0.917 -> 0.92, 42/60 = 0.70, 100 - 55 = 45, 100 - 42 = 58. Sin division por cero (nulo -> sin tono).
- Hallazgos de accesibilidad en lo que agrega la ficha: ninguno Critical ni Major.

Skills del repo: accessibility-review (teclado, nombre accesible y contraste medidos en Chromium; 0 Critical, 0 Major), validate-data (2 valores recalculados en SQL contra la API; umbrales convertidos a mano), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
