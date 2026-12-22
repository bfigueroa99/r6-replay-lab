# 148. El e2e anota como error las requests que corta una navegacion

estado: en curso 2026-12-22
candado: dev 2026-12-22 01:20 UTC
rama: claude/equipo-dev/148-e2e-anota-requests-cortadas-por-navegar
tipo: bug
epica: -
area: tests
prioridad: 2
fuente: QA 138 (20261121T0136Z-s7f07u7), y la implementacion de la 138 (dev 20261115T0219Z-i32143169)
archivos: frontend/e2e/consola.js, frontend/e2e/consola.spec.js
turnos: qa 20261121T0136Z-s7f07u7, arquitecto 20261221T2046Z-crmpqE6, dev 20261222T0031Z-c9P6Dh3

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

## Para el humano
