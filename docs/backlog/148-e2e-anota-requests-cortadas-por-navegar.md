# 148. El e2e anota como error las requests que corta una navegacion

estado: aprobado
candado: -
rama: claude/equipo-dev/148-e2e-anota-requests-cortadas-por-navegar
tipo: bug
epica: -
area: tests
prioridad: 2
fuente: QA 138 (20261121T0136Z-s7f07u7), y la implementacion de la 138 (dev 20261115T0219Z-i32143169)
archivos: frontend/e2e/consola.js, frontend/e2e/consola.spec.js
turnos: qa 20261121T0136Z-s7f07u7, arquitecto 20261221T2046Z-crmpqE6, dev 20261222T0031Z-c9P6Dh3, revisor 20261222T0159Z-ciYoKui, qa 20261222T0234Z-c94dc9R

## PR

## Que gana quien usa la app

Trabajo interno: `check.sh` deja de salir rojo por un e2e que no fallo. Con
el contenedor cargado, un test que hace `page.goto` mientras la pagina
anterior todavia espera sus `/api/...` corta esas requests, y
`vigilarConsola` (`frontend/e2e/consola.js`, evento `requestfailed`) las
anota como `request fallida: ... (net::ERR_ABORTED)`: la puerta cae, se
repite entera (unos 7 minutos) y un rojo de verdad se confunde con este.

## Repro

- QA 138, `verificar.sh` sobre 143ec6a5e (2026-11-21, 3 de 3 cupos del
  contenedor ocupados): `humo.spec.js:181` "Operadores muestra si repites o
  cambias de operador" cae en `expect(errores).toEqual([])` con
  `request fallida: http://127.0.0.1:21299/api/filters/ (net::ERR_ABORTED)` y
  `.../api/operators/pool/?side=Defense (net::ERR_ABORTED)`; el test navega
  tres veces seguidas (`/operadores`, `?side=Defense`, `?operator=Ash`). 122
  e2e pasaron; la corrida siguiente sobre el mismo commit salio verde.
- Dev 138 (2026-11-15, sobre 390993bd9): `accesibilidad.spec.js` "ninguna
  tabla deja una columna sin nombre" cayo por una request abortada de
  `/api/trends/?limit=25` en `/tendencias`; al repetir, verde.

## Criterios de aceptacion

- [ ] Una request a `/api/` o `/assets/` cortada por una navegacion de la
      propia prueba (`net::ERR_ABORTED` con la pagina ya navegando a otra
      URL) no cuenta como error; cualquier otra falla de request sigue
      contando. Test del criterio (p. ej. un e2e que navega con una request
      demorada por `page.route` y otro que la aborta sin navegar).
- [ ] Un 404 o un 500 de `/api/` sigue haciendo caer el test que lo ve.
- [ ] `check.sh` en verde.

## Fuera de alcance

- Reintentos de Playwright (la config los prohibe a proposito).
- Cambiar los numeros que afirma algun test.

## Diseno

(arquitecto 20261221T2046Z-crmpqE6, sobre dev 8bbdb0c) Filtros duros: pasa
(solo el vigilante del e2e; sin red, sin dependencias, sin tocar
`playwright.config.js` ni los reintentos, que la frontera protege). Ficha
chica y de una forma obvia: sin consenso ni arena.

**Regla.** Una request se emite durante una "navegacion" de la pagina
principal. `vigilarConsola` numera las navegaciones: cada request con
`request.isNavigationRequest() && request.frame() === page.mainFrame()` suma 1
a `navegacion` (es el `request` del documento nuevo, que Chromium emite antes
de cortar las del documento viejo). En el evento `request` de cualquier otra
request se guarda en un `WeakMap` la navegacion vigente. En `requestfailed`,
si `request.failure()?.errorText === 'net::ERR_ABORTED'` y la navegacion
guardada para esa request es menor que la vigente, no se anota (la corto la
prueba al irse de la pagina). Todo lo demas se anota igual que hoy: un
`ERR_ABORTED` sin navegacion de por medio, `ERR_FAILED`, `ERR_CONNECTION_*`,
y los 404 y 500 siguen entrando por `console` ("Failed to load resource").

**Archivos:**
- `frontend/e2e/consola.js`: la regla de arriba dentro de `vigilarConsola`,
  con el comentario de por que (repro de la QA 138); la firma y el array que
  devuelve no cambian (83 usos en `humo.spec.js` y otros 9 archivos).
- `frontend/e2e/consola.spec.js` (nuevo, corre con los demas; no lleva
  numeros del seed):
  - `una request cortada por navegar no cuenta como error`: `page.route('**/api/filters/**')`
    retiene la request hasta ver la request de navegacion siguiente (un
    `Promise` que resuelve en `page.on('request')` con
    `isNavigationRequest()`) y entonces `route.abort('aborted')`;
    `page.goto('/operadores')`, `page.goto('/partidas')`, esperar
    `networkidle`; `errores` es `[]`.
  - `una request abortada sin navegar sigue contando`: `route.abort('aborted')`
    de inmediato sobre `/api/filters/` y sin navegar; `errores` trae una
    entrada `request fallida: .../api/filters/ (net::ERR_ABORTED)`.
  - `un 500 de la api sigue contando`: `route.fulfill({ status: 500 })` sobre
    `/api/filters/`; `errores` no queda vacio (el error de consola del
    recurso, o el `pageerror` si la pagina lo lanza: el test afirma
    `errores.length > 0`, no el texto exacto del navegador).
  - Cada test hace `page.unrouteAll({ behavior: 'ignoreErrors' })` al final.
- No se tocan `humo.spec.js` ni `accesibilidad.spec.js`: la `archivos:` de
  la ficha los nombraba por el repro; el arreglo es del vigilante.

**Orden:** los tres tests con la regla vieja (el primero tiene que fallar:
rojo visto), despues `consola.js`, despues `check.sh` completo dos veces
seguidas (la segunda tambien verde: el flake no tiene que volver).

**Puede romperse:** un test que hoy espera un `ERR_ABORTED` como error (no
hay ninguno: `git grep ERR_ABORTED frontend/e2e` solo da `consola.js`); una
navegacion por `history.pushState` (React Router) no es `isNavigationRequest`
y no suma: un `ERR_ABORTED` tras un cambio de ruta en el cliente sigue
contando, que es lo correcto (la app no deberia abortar sus requests sola).

**Verificacion manual:** ninguna en el PC; la prueba es la segunda corrida
verde de `check.sh` y, si aparece, el mismo repro de la QA 138 con el
contenedor cargado.

Skills: no aplica (Playwright ya en el repo; sin dominio nuevo).
Skills del repo: testing-strategy (el vigilante se prueba con e2e propios, deterministas con `page.route`, sin tocar los numeros del seed), systematic-debugging (causa: las requests del documento viejo que corta el `goto` siguiente; spike en el scratchpad con latencia emulada no lo reprodujo a mano, por eso los tests lo fuerzan con `route.abort('aborted')`).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T0031Z-c9P6Dh3)

Quedo:

- `frontend/e2e/consola.js`: `vigilarConsola` numera las navegaciones de la
  pagina principal (request de navegacion del `mainFrame`) y guarda en un
  `WeakMap` en que navegacion nacio cada request y si nacio con una navegacion
  en camino. En `requestfailed`, un `net::ERR_ABORTED` de una request nacida
  antes de la ultima navegacion, o durante una navegacion en camino, no se
  anota. Todo lo demas se anota igual que antes (`ERR_FAILED`,
  `ERR_CONNECTION_*`, un ERR_ABORTED sin navegacion de por medio, y los 404 y
  500 por `console`). La firma y el array que devuelve no cambian.
- `frontend/e2e/consola.spec.js` (nuevo, 3 tests): `una request cortada por
  navegar no cuenta como error` (retiene `/api/filters/` de `/operadores`
  hasta la request de navegacion a `/partidas` y la aborta);
  `una request abortada sin navegar sigue contando` (una sola entrada
  `request fallida: .../api/filters/ (net::ERR_ABORTED)`);
  `un 500 de la api sigue contando` (algun error que diga `500`).
  `afterEach` con `unrouteAll({ behavior: 'ignoreErrors' })`.

Desvios del diseno:

- **El tramo "en camino".** Con solo la regla del diseno (contar la request de
  navegacion) el test seguia rojo: el documento viejo sigue pidiendo cosas
  despues de que sale la request de navegacion y antes de que el nuevo se
  confirme, y Chromium tambien las corta. Depurado con marcas de tiempo:
  `/api/health/`, `/api/import/progress/` y `/api/operators/?min_rounds=1`
  nacian en la navegacion 2 con el frame todavia en `/operadores` y caian con
  ERR_ABORTED al confirmarse `/partidas`. Por eso el tramo entre la request
  de navegacion y el `framenavigated` al destino (o el `requestfinished` /
  `requestfailed` de la request de navegacion, si no hay documento nuevo)
  tambien cuenta como del documento viejo.
- En el primer test, `page.waitForRequest` antes de navegar: sin eso, a veces
  `/operadores` todavia no habia pedido `/api/filters/` y la request retenida
  era la de `/partidas` (el test cortaba la request equivocada).
- El test del 500 afirma un error que diga `500` (pedido de la revision
  ciega) y no solo `length > 0`.

TDD: los 3 tests con el `consola.js` de dev: el primero rojo
(`request fallida: .../api/filters/`, `/api/operators/after-result/`,
`/pool/`, `/sites/ (net::ERR_ABORTED)`, la forma del repro de la QA 138), los
otros dos verdes (ya lo cumplia). Con el arreglo: 3 de 3, cinco corridas
seguidas.

Mutacion: sacar la rama `enCamino` no hace caer ningun test (3 de 3 en 3
corridas): esa rama no tiene un test determinista; la cubre lo depurado de
arriba. Forzar ese orden con `page.route` pide retener el commit del
documento nuevo, que Playwright no expone.

Revision ciega (subagente con `omc-code-reviewer.md` y el prompt de
`revision.md`, eje de estandares): aprobar, 4 LOW. Corregidos: (1)
`framenavigated` de un `replace` de React Router en el documento viejo
cerraba el tramo antes de tiempo -> ahora solo lo cierra la URL de destino;
(2) una navegacion sin documento nuevo (204) dejaba el tramo abierto -> lo
cierra tambien su `requestfinished`; (4) el test del 500 aceptaba cualquier
error. Sin corregir: (3) la rama `enCamino` sin test (arriba).

Verificacion: `verificar.sh` VERDE e627c8e6a dos veces seguidas (la segunda
con `--de-nuevo`): 1454 tests backend, 472 vitest, 128 e2e, en 255 s y 245 s.
Antes, VERDE 912d0d605 (la version previa a la revision).

Skills: no aplica.
Skills del repo: systematic-debugging (causa con marcas de tiempo: requests del documento viejo nacidas con la navegacion en camino; dos arreglos, el segundo verde), test-driven-development (rojo visto con el vigilante viejo), testing-strategy (e2e deterministas con `page.route`, sin numeros del seed), verification-before-completion (dos verdes completos a la vista).
OMC: plan=— · revisión=4 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre ac0b456

(revisor 20261222T0159Z-ciYoKui; la rama con `origin/dev` c6a94dd fusionado, sin conflicto)

Veredicto: aprobar -> `revisado`.

Partida en verde: `verificar.sh` VERDE ac0b4560f en 248s (1456 tests backend, 472 vitest, 128 e2e).

Revision a ciegas, eje de estandares (el tipo `omc-code-reviewer` no existe en la sesion: subagente
con su archivo de agente) sobre `git diff origin/dev...HEAD -- . ':(exclude)docs/backlog'` (2
archivos, +109/-3). Sin eje de intencion aparte (menos de 150 lineas) ni de seguridad (solo e2e).

Hallazgo descartado por el lider:
- [test] MEDIUM `consola.spec.js:19-47` ("el test de la request cortada podria pasar sin el
  arreglo"): no se sostiene. Con el `consola.js` de `origin/dev` y `E2E_CHROMIUM` apuntando al
  Chromium del contenedor, `npx playwright test e2e/consola.spec.js` da el primero en rojo con
  `request fallida: .../api/filters/`, `/api/operators/pool/`, `/after-result/` y `/sites/`
  (`net::ERR_ABORTED`) y los otros dos verdes; con el de la rama, los tres verdes (en el VERDE de
  arriba). Coincide con el rojo que anoto el Dev.

Confirmados por el lider (leidos en el codigo), todos LOW, ninguno bloquea:
- [test] `consola.spec.js:36`: la rama `enCamino` (requests nacidas con la navegacion en camino) no
  la ejercita ningun test: el caso cubre `origen.navegacion < navegacion`. Arreglo: un caso que
  nazca dentro del tramo, o decirlo en el comentario.
- [test] `consola.spec.js:67`: `errores.some((e) => e.includes('500'))` acepta cualquier texto con
  "500". Arreglo: exigir tambien `status of 500`.
- [bug] `consola.js:41-48`: `frame.url()` trae el hash y `destino` no (un `goto('...#ronda-N')`
  cierra el tramo recien en `requestfinished`), y `cerrarTramo` no compara la URL con `destino`.
  Solo afloja la ventana en que se perdona un `ERR_ABORTED` de una navegacion de la prueba; fuera de
  eso sigue contando. Arreglo: comparar sin el hash y exigir `request.url() === destino`.
- [regla] el comentario dice que lo que aborta la app sola sigue contando, pero una navegacion
  completa de la app (`window.location`, un `<a href>` sin Router) tambien abre tramo. La app no la
  usa hoy. Arreglo: matizar el comentario.

Ficha:
1. Request cortada por una navegacion de la prueba no cuenta; otra falla si: los tres tests de
   `consola.spec.js` (rojo visto sin el arreglo, arriba). Cubierto.
2. Un 500 de `/api/` sigue haciendo caer el test: `un 500 de la api sigue contando` (ver LOW 2).
   Cubierto.
3. `check.sh` en verde: arriba. Cubierto.

`archivos:` respetado; no toca la configuracion de Playwright ni reintentos. Sin `console.log`.

Skills: no aplica.
Skills del repo: omc (receta 2: estandares a ciegas; 1 MEDIUM descartado con repro, 4 LOW confirmados), verification-before-completion (verde y rojo a la vista en este turno).
OMC: plan=— · revisión=1 MEDIUM descartado, 4 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre a2196ab

(qa 20261222T0234Z-c94dc9R; la rama con `origin/dev` f680e5e fusionado, sin conflicto)

Veredicto: todos los criterios con evidencia -> `aprobado`.

- Puerta: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --`
  -> `VERDE a2196ab43 en 197s: 1463 tests backend, 478 vitest, 129 e2e` (salida 0).
- `cd frontend; E2E_CHROMIUM=/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell
  npx playwright test e2e/consola.spec.js --trace off` -> 3 passed.
- Criterio 1 (mutacion de `consola.js`): ignorar todo `ERR_ABORTED` tumba «una request abortada sin
  navegar sigue contando»; sacar el filtro tumba «una request cortada por navegar no cuenta como
  error». Restaurado.
- Criterio 2: el 500 lo cubre el spec; un 404 con una spec temporal (`route.fulfill` 404 en
  `/api/filters/`, `goto /operadores`, borrada despues) tambien queda anotado: passed.
- El flake de la repro: 4 procesos de CPU al 100 % y `npx playwright test e2e/humo.spec.js -g
  "Operadores muestra si repites" --repeat-each 8` -> 8 passed, sin `ERR_ABORTED`.
- Hallazgo LOW (no bloquea): sacar `origen.enCamino ||` deja pasar los 3 tests; el tramo «en camino»
  (requests nacidas entre el `goto` y `framenavigated`) no tiene test propio. Idea para una ficha
  `tests` si el flake vuelve.

Skills del repo: verification-before-completion (verde a la vista en este turno). No aplican
accessibility-review ni validate-data: no toca pantallas ni numeros.
OMC: plan=— · revisión=— · verificación=PASS (omc-verifier: 3/3 VERIFIED; 1 MEDIUM: la rama `enCamino` sin test propio, la misma que dejo viva M3; 3 LOW)


## Para el humano
