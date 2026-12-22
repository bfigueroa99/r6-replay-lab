# 148. El e2e anota como error las requests que corta una navegacion

estado: entregado
candado: -
rama: claude/equipo-dev/148-e2e-anota-requests-cortadas-por-navegar
tipo: bug
epica: -
area: tests
prioridad: 2
fuente: QA 138 (20261121T0136Z-s7f07u7), y la implementacion de la 138 (dev 20261115T0219Z-i32143169)
archivos: frontend/e2e/consola.js, frontend/e2e/consola.spec.js
turnos: qa 20261121T0136Z-s7f07u7, arquitecto 20261221T2046Z-crmpqE6, dev 20261222T0031Z-c9P6Dh3, revisor 20261222T0159Z-ciYoKui, qa 20261222T0234Z-c94dc9R, release 20261222T0234Z-c94dc9R

## PR

Titulo: `[equipo-dev][tests] El e2e no anota las requests que corta la propia prueba al navegar`

### Que cambia

Trabajo interno: `check.sh` deja de salir rojo cuando un e2e navega con requests en vuelo y
Chromium las corta (`net::ERR_ABORTED`). Un rojo del e2e vuelve a significar un error de la app;
los 404, 500 y las requests abortadas sin navegar siguen contando.

### Por que esto y no otra cosa

Ficha 148 (bug, de la QA de la 138: dos rojos falsos con el contenedor cargado). Se arregla el
vigilante (`frontend/e2e/consola.js`), no los tests que navegan ni los reintentos de Playwright,
que la frontera protege y esconderian bugs intermitentes.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (en la QA: 1463 tests backend,
  478 vitest, 129 e2e).
- Tests nuevos (`frontend/e2e/consola.spec.js`): request cortada por navegar no cuenta; abortada
  sin navegar sigue contando; un 500 sigue contando.
- QA: mutaciones del filtro (caen los tests que corresponden), un 404 con spec temporal, y el test
  del repro 8 de 8 con 4 CPU al 100 %.
- OMC: revisión=1 MEDIUM descartado con repro y 4 LOW [revisor] · verificación=PASS [qa]
- Skills del repo: testing-strategy, systematic-debugging, verification-before-completion.

### Riesgos y lo que no entra

El tramo «en camino» (requests nacidas entre el `goto` y la confirmacion del documento nuevo) no
tiene test propio: la QA lo saco y los 3 tests siguieron verdes. Solo afecta al e2e, no a la app.

### Como probarlo en 2 minutos

`cd frontend; npx playwright test e2e/consola.spec.js` -> 3 passed.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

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

- [x] Una request a `/api/` o `/assets/` cortada por una navegacion de la
      propia prueba (`net::ERR_ABORTED` con la pagina ya navegando a otra
      URL) no cuenta como error; cualquier otra falla de request sigue
      contando. Test del criterio (p. ej. un e2e que navega con una request
      demorada por `page.route` y otro que la aborta sin navegar).
- [x] Un 404 o un 500 de `/api/` sigue haciendo caer el test que lo ve.
- [x] `check.sh` en verde.

## Fuera de alcance

- Reintentos de Playwright (la config los prohibe a proposito).
- Cambiar los numeros que afirma algun test.

## Diseno

(arquitecto 20261221T2046Z-crmpqE6) `vigilarConsola` numera las navegaciones del `mainFrame` y no
anota un `net::ERR_ABORTED` de una request nacida antes de la ultima; todo lo demas se anota igual.
Tres e2e deterministas con `page.route`. Detalle en `git log`.

## Implementacion

(dev 20261222T0031Z-c9P6Dh3) El diseno, mas el tramo «en camino» (entre la request de navegacion y
`framenavigated` al destino): sin el, el primer test seguia rojo en sus corridas. TDD: el primer
test rojo con el `consola.js` de dev, con la forma del repro de la QA 138.

## Revision 2026-12-22 sobre ac0b456

(revisor 20261222T0159Z-ciYoKui) Aprobar: 1 MEDIUM descartado con repro (sin el arreglo el test cae
con 4 `ERR_ABORTED`) y 4 LOW sin corregir que no bloquean. Detalle en `git log`.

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
