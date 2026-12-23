# 153. El resultado de importar a la vista y anunciado

estado: aprobado
candado: -
rama: claude/equipo-dev/153-resultado-de-importar-a-la-vista
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#150 (estudio de UX R6-4, WCAG 4.1.3)
archivos: frontend/src/importacion.js, frontend/src/importacion.test.js, frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/humo.spec.js, frontend/e2e/aviso-de-importar.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0207Z-ciYoKui, dev 20261222T1954Z-vgn395c, revisor 20261222T2029Z-vpl079i, qa 20261223T1646Z-r6it01, dev 20261223T1746Z-r6it07, revisor 20261223T1803Z-r6it10, qa 20261223T1814Z-r6it11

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

## Revision 2026-12-22 sobre 6b34428

(revisor 20261222T2029Z-vpl079i, contexto nuevo de la rotacion de loops; la rama con `origin/dev` 03553b9 fusionado, que trae la 155: conflicto de contexto en `App.jsx` (`cerrarAviso` de esta ficha junto al menu de la 155), resuelto dejando los dos bloques; `styles.css` sin conflicto)

Veredicto: aprobar -> `revisado` (sin CRITICAL ni HIGH).

Partida en verde: `verificar.sh` VERDE 6b34428b5 en 278s (1472 tests backend, 520 vitest, 167 e2e).

Revision a ciegas en el eje de estandares (`revision.md`; diff de ~140 lineas y un solo tema, sin eje de intencion), hecha por el lider como pasada propia (este contexto no lanza subagentes): aprobar con 1 MEDIUM. Sin seguridad: solo frontend, sin POST nuevo, red ni dependencias.

Ejercitado en Chromium (script en el scratchpad, `runserver` sobre base sembrada con `seed_demo`, carpeta de replays inexistente): `/partidas` y `/` a 1280x800 y 390x700, «Importar replays» con la pagina arriba; el aviso aparece abajo al centro (1280: y=730, 54x560 px; 390: y=616, 68x358 px) y despues se recorre la pagina con Tab hasta el aviso.

Confirmados por el lider:
- [bug] MEDIUM `frontend/src/styles.css:555` (`.aviso-flotante`, tras fusionar dev): con el aviso abierto, un elemento enfocado con Tab puede quedar tapado entero por el aviso (WCAG 2.4.11, Focus Not Obscured, AA), porque el navegador desplaza el foco a la vista sin contar la tarjeta fija. Repro: base sembrada, 1280x800, `/`, «Importar replays», Tab hasta el enlace «Bank» de «Últimas partidas»: su caja (y=743) queda dentro de la del aviso (730-784). A 390x700 en `/partidas`, tres fechas de la tabla (y=622-634) quedan dentro (616-684). El aviso no se va solo y cerrarlo exige mover el foco a «Cerrar». Arreglo sugerido: `html:has(.aviso-flotante .panel) { scroll-padding-bottom: <alto del aviso + 16 px>; }`, y un e2e que enfoque el ultimo enlace del Inicio con el aviso abierto y compare su caja con la del aviso.

Descartado: el boton «Importar replays» del estado vacio (`ui.jsx:372`) usa `disabled={importing}` y no mira la importacion automatica; esta ficha no lo toca (previo).

Ficha: criterio 1 cubierto (status siempre en el DOM dentro de `.aviso-flotante` fijo; e2e `el resultado de importar se ve aunque la pagina este abajo`); criterio 2 cubierto (el progreso sigue en el boton, «Importando N de M», y en «Leyendo …», sin endpoint nuevo); criterio 3 cubierto (`avisoManual` con 6 vitest); criterio 4 cubierto (e2e: desplazada >300 px, `toBeInViewport`, `role="status"`, foco en el boton); criterio 5 cubierto (Cerrar vacia el status y devuelve el foco; e2e con `vigilarConsola`). Diff dentro de `archivos:`; sin `console.log`; identificadores sin tildes, UI con tildes.

Skills del repo: accessibility-review (2.4.11 medido con Tab en dos anchos; 4.1.3 y 2.4.3 cubiertos por el e2e), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=1 MEDIUM (0 arreglados, confirmado; pasada propia) · verificación=—

## QA 2026-12-23 sobre 2a32db6

(qa 20261223T1646Z-r6it01; la rama con `origin/dev` 2a90e19 fusionado, que trae la 109, sin conflictos)

Veredicto: `con hallazgos`: dos Major en lo que agrego la ficha. Los dos se arreglan en `styles.css`.

Partida en verde: `verificar.sh` VERDE 2a32db6e2 en 482s (1498 tests backend, 524 vitest, 168 e2e).

Ejercitado en Chromium con `manage.py migrate` + `seed_demo --force` sobre una base temporal, `REPLAY_DIR` inexistente y `runserver`, a 1280x800 y 390x700, en `/`, `/partidas` y `/datos`; y otra vez con la base vacia.

**Hallazgos (para el Dev):**

1. **Major, WCAG 2.4.11 (Focus Not Obscured, AA). El aviso tapa entero el elemento enfocado con Tab.** Es el MEDIUM de la revision, reproducido. Repro: base sembrada, «Importar replays», subir y recorrer con Tab. Tapados enteros: 1280x800 `/`: 1 de 51 («Bank», y=743-767, aviso 730-784); 390x700 `/`: 2 de 54 («Bank» y «desde R1 · Bank · 2026-08-05»); 390x700 `/partidas`: 3 de 45 (las fechas 2026-08-03 11:00, 2026-08-02 05:00 y 2026-08-01 20:00; aviso 616-684). El aviso no se va solo, asi que sigue tapando hasta cerrarlo.
   Arreglo probado inyectando CSS en la pagina: `html:has(.aviso-flotante .panel) { scroll-padding-bottom: 100px; }` deja 1 caso (390 `/partidas`, la ultima fila: al final de la pagina no queda scroll); sumando `body:has(.aviso-flotante .panel) { padding-bottom: 100px; }` quedan 0 en las seis combinaciones. Un aviso de mas de ~80 px de alto (error largo) pide mas relleno. Cubrirlo con un e2e que recorra con Tab y compare cajas.
2. **Major. Un error con una ruta larga saca «Cerrar» de la pantalla.** `.aviso-flotante > [role='status']` es `flex: 1` sin `min-width: 0` ni corte de palabra: un tramo sin espacios lo ensancha mas que la tarjeta, el texto queda cortado y el boton no se alcanza con el mouse ni al tacto (con teclado si). `job.error` es `f"{tipo}: {exc}"` (`ingest.py:465`), y un `OSError` de Windows trae la ruta. Repro con el CSS del build: el texto «Error al importar: OSError: [WinError 1117] No se pudo leer: 'D:\\Juegos\\Ubisoft\\Ubisoft_Game_Launcher\\games\\RainbowSixSiege\\MatchReplay\\Match-2026-08-05_20-11-03-123'» (mensaje armado para la prueba, con la forma que da Python) deja «Cerrar» en x=675-731 a 390 px de ancho (fuera) y en x=1019-1075 a 1280 (fuera de la tarjeta, que termina en 920). La ruta por defecto de Steam, con espacios, si cabe.
   Arreglo probado igual: `min-width: 0; overflow-wrap: anywhere;` en el status; «Cerrar» queda en x=301-357 a 390 px.

**Criterios:**

1. Contenedor fijo, `role="status"` desde el inicio: pasa. Caja 360,730 560x54 a 1280 y 16,616 358x68 a 390, sin scroll horizontal; abajo de todo en las tres paginas. Falla el borde del hallazgo 2.
2. Progreso: pasa. Con `/api/import/` y `/api/import/progress/` simulados, el boton dice «Importando 3 de 10»; Enter, Espacio y clic mientras importa no mandan otro POST (1 en total) y el foco se queda en el boton.
3. Conteo: pasa. «Se importó 1 partida nueva.», «Se importaron 3 partidas nuevas. 2 con error: el detalle está en Datos.», «Error al importar: Failed to fetch» con el POST caido; un error con `<b>` sale como texto.
4. e2e con la pagina abajo: pasa (`el resultado de importar se ve aunque la pagina este abajo`), y el foco no salta en las seis combinaciones.
5. Cerrar: pasa con teclado (status vacio, foco de vuelta en «Importar replays»), consola limpia, el aviso sigue al navegar y el siguiente lo reemplaza. Falla con mouse en el hallazgo 2.

Accesibilidad: contraste del texto 14,2:1 y de «Cerrar» 12,9:1; «Cerrar» mide 56x28 px (2.5.8 pide 24). API: `GET /api/import/` 405, `POST` sin JSON 415, `matches/?page=-1` y `overview/?until=foo` 200.

Mutacion: sin la rama de `job.error` cae «un error de la importacion manda sobre el conteo»; con el singular roto cae «una partida, en singular». Chunk inicial: 204 347 bytes contra 203 890 de dev (+0,2 %). Sin migracion, parser ni metricas nuevas.

Previo, no de esta ficha: en la base vacia, el «Importar replays» del estado vacio (`ui.jsx`, `disabled`) suelta el foco al `body` al apretarlo; va como idea a `ALCANCE.md`.

Skills: cazar-bugs (de turno; clases «lo que manda otro sistema» y «bordes» sobre `avisoManual` y el aviso: de ahi sale el hallazgo 2).
Skills del repo: accessibility-review (0 Critical, 2 Major: 2.4.11 y «Cerrar» fuera de pantalla), verification-before-completion (salida a la vista en este turno).
OMC: plan=— · revisión=— · verificación=FAIL (receta 3, pasada propia: criterios 2, 3 y 4 VERIFIED; 1 y 5 PARTIAL por los hallazgos)

## Implementacion 2026-12-23 (arreglo de los hallazgos de QA)

(dev 20261223T1746Z-r6it07, sobre la rama con `origin/dev` d4be7f91 fusionado, sin conflictos)

**Hallazgo 1 (foco tapado, 2.4.11):** arreglado. Causa: al enfocar, el navegador desplaza lo justo
para que el elemento entre en la ventana, y no sabe que abajo hay una tarjeta fija; en la ultima fila,
ademas, no queda pagina para subirla. `styles.css`: con el aviso abierto, `scroll-padding-bottom` en
`html` y el mismo `padding-bottom` en `body`. Desvio de los 100 px que propuso QA: el alto se mide
(`ResizeObserver` en `App.jsx`, variable `--alto-aviso`), porque un error largo ocupa varias lineas (152
px a 390 con uno de 170 letras) y con un alto fijo de una linea el del hallazgo 2 tapa cinco fechas. Al cerrar, el relleno se va.

**Hallazgo 2 («Cerrar» fuera de la pantalla):** arreglado con `min-width: 0` y
`overflow-wrap: anywhere` en el status, como propuso QA.

**Tests** (`frontend/e2e/aviso-de-importar.spec.js`, nuevo, 6): `el aviso corto no tapa el foco en ...`
(1280 `/`, 390 `/`, 390 `/partidas`), `el aviso largo no tapa el foco en /partidas` (390) y
`un error con una ruta larga se lee entero y se cierra con el mouse` (390 y 1280). Los 6 en rojo antes
del codigo, con los casos de QA («Bank (y=743)» a 1280). Mutaciones: con el alto fijo de una linea cae
el largo; sin el relleno del `body` caen el corto y el largo de `/partidas`.

**Comprobado aparte** (script temporal, no queda en el repo): 11 paginas a 1280x800 y 390x700 con un
error largo, Tab y Shift+Tab: 0 elementos tapados enteros en los 44 recorridos. Quedan cruces
parciales a 390 (1 por recorrido en `/partidas`, `/tendencias` y `/duelos`), que 2.4.11 (AA) admite.

Previo, no de esta ficha: `/tendencias` a 390 px desborda a lo ancho (`scrollWidth` 843, tambien sin
aviso): ya es la idea T13.

`verificar.sh`: VERDE f6760d96f (1513 tests backend, 531 vitest, 175 e2e), con esta ficha como unico cambio sin commitear.

Skills: no aplica (arreglo ya probado por QA).
Skill de turno (skillsf99): ux-copy, sobre los textos del aviso: el boton nombra su accion y el conteo es claro; «Error al importar: <excepcion>» dice que paso pero no que hacer. El diseno fija ese texto, asi que no se toca: va como idea T19 a `ALCANCE.md`.
Skills del repo: systematic-debugging (causa de cada hallazgo antes del arreglo), test-driven-development (6 en rojo antes del codigo), modern-web-guidance (`persistent-toast-notifications`, ya aplicada; sus guias no cubren `scroll-padding` para un aviso fijo), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre b61aa0d

(revisor 20261223T1803Z-r6it10; la rama con `origin/dev` aa18821 fusionado, que trae la 147, sin conflictos)

Veredicto: aprobar -> `revisado` (sin CRITICAL, HIGH ni MEDIUM).

`verificar.sh`: VERDE 9a4e5e91c al partir (1530 tests backend, 534 vitest, 176 e2e) y VERDE b61aa0df6 con el test que
agrego la revision (1530, 534, 177).

Revision a ciegas con `revision.md`, pasada propia del revisor (este turno no lanza subagentes). Sin eje de seguridad: solo
frontend, sin POST, red, rutas ni dependencias nuevas.

Los dos hallazgos de QA estan arreglados. Medido en Chromium con un `OSError` simulado sin espacios de unas 170, 600 y 3000
letras, a 1280x800, 390x700, 700x360 y 320x256: sin scroll horizontal, «Cerrar» siempre dentro de la tarjeta, el foco vuelve a
«Importar replays», el relleno de la pagina se va al cerrar y la consola queda limpia. Los seis e2e del Dev pasan.

Hallazgos (no frenan):
- [bug] LOW `frontend/src/styles.css`, `.aviso-flotante`: no tiene alto maximo.
  Que pasa: un error muy largo empuja el principio del texto y «Cerrar» por arriba de la pantalla.
  Repro: unas 3000 letras a 390x700 dejan «Cerrar» en y=-141; 600 letras a 320x256, en y=-18..10. Con 600 a 390x700 cabe
  (y=489), y una ruta de Windows ronda las 260: no se espera con un error real. Con teclado se cierra igual (Enter).
  Arreglo sugerido: `max-height: calc(100vh - 32px)` en la tarjeta y `overflow-y: auto` en el status.
- [bug] LOW `frontend/src/App.jsx`, `cerrarAviso`: en `/ruleta` con el modo streamer la barra esta oculta, asi que al cerrar
  el foco cae al `body`. Ahi los atajos (Espacio, Escape) van en `document` y siguen andando.

Test agregado: `mientras importa, el boton dice el avance, conserva el foco y no manda otro POST`
(`aviso-de-importar.spec.js`). El criterio 2 y el paso de `disabled` a `aria-disabled` solo los habia mirado QA a mano.
Mutaciones: con `onClick={runImport}` siempre puesto cae con 4 POST en vez de 1; con `disabled`, cae en `toBeFocused`.

Previo, no de esta ficha: en `/ruleta` la barra espaciadora sobre un boton enfocado gira la ruleta y no aprieta el boton
(`Ruleta.jsx`, `onKey` solo exceptua campos). Se ve con «Cerrar»: el aviso sigue ahi; con Enter se cierra. Va como idea T21 a
`ALCANCE.md`.

Criterios: 1 cubierto (status fijo y siempre en el DOM; `humo` y `accesibilidad`); 2 cubierto (test nuevo); 3 cubierto (6
vitest de `avisoManual` y el test nuevo); 4 cubierto (`el resultado de importar se ve aunque la pagina este abajo`); 5 cubierto
(Cerrar con teclado y con mouse, `vigilarConsola`). Diff dentro de `archivos:`; sin numeros nuevos para `metricas.md`; sin
`console.log`; identificadores sin tildes y UI con tildes.

Skill de turno (skillsf99): react-patterns, sobre el diff: el `ResizeObserver` se desconecta y borra su variable al limpiar,
`ocupado` se deriva en el render sin estado propio, y el foco se maneja en el evento y no en un efecto. Sin hallazgos de ahi;
su punto de botones alcanzables con teclado llevo a probar Espacio y Enter (T21).
Skills del repo: verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=2 LOW (0 arreglados; pasada propia) · verificación=—

## QA 2026-12-23 sobre 48024662

(qa 20261223T1814Z-r6it11; dev aa188215 ya fusionado) Veredicto: aprobado.

`verificar.sh`: VERDE 480246622 en 506s (1530 tests backend, 534 vitest, 177 e2e).

Ejercitado en Chromium (script en el scratchpad) con `runserver` sobre `seed_demo` y sobre una base vacia con una carpeta de
replays con un `.rec` de bytes al azar. Los dos hallazgos de la QA anterior:
- **Foco tapado (2.4.11): arreglado.** `/`, `/partidas`, `/tendencias`, `/duelos` y `/datos`, a 1280x800 y 390x700, aviso corto
  y con la ruta larga, Tab y Shift+Tab: 40 recorridos, 0 elementos tapados enteros.
- **«Cerrar» fuera de la pantalla: arreglado.** En los 20 casos queda dentro de la tarjeta y de la ventana (56x28 px); se cierra
  con el mouse, el foco vuelve a «Importar replays» y el relleno del `body` vuelve a 0.

**Criterios:**
1. Status fijo y en el DOM desde el inicio, vacio: pasa (1280: 360,730 560x54; 390: 16,616 358x68).
2. Progreso: pasa (`mientras importa, el boton dice el avance, conserva el foco y no manda otro POST`).
3. Conteo: pasa. Con el `.rec` roto, sin simular: «No había partidas nuevas para importar. 1 con error: el detalle está en
   Datos.»; con el POST caido, «Error al importar: Failed to fetch».
4. Pagina desplazada abajo: pasa; el aviso se ve y el foco sigue en el boton en los 20 casos.
5. Cerrar: pasa con mouse y con Espacio; el aviso sigue al navegar; dos importaciones seguidas con el mismo resultado vacian
   y rellenan el status, asi que se vuelve a anunciar. Consola limpia.

Accesibilidad: status y boton «Cerrar el aviso» en el arbol; contraste 14,2:1 y 12,9:1; anillo de foco de 2 px con Tab. API:
`GET /api/import/` 405, `POST` sin JSON 415, `matches/?page=-1` y `overview/?until=foo` 200.

Mutacion: sin `scroll-padding-bottom` caen 4 de `aviso-de-importar.spec.js`; sin `min-width` ni `overflow-wrap`, 2; sin la rama
de `job.error`, 1 de vitest. Chunk inicial: 204,48 kB contra 203,89 kB de dev (+0,3 %). Sin migracion, parser ni metricas nuevas.

No se probo con un lector de pantalla de verdad (NVDA o Narrador): queda en «Verificar en el PC».

Skills del repo: accessibility-review (0 Critical, 0 Major), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (receta 3, pasada propia: criterios 1 a 5 VERIFIED)

## Para el humano

(nada)
