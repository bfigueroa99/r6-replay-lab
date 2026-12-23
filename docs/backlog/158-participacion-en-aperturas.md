# 158. Cuantas veces te metes en el primer duelo

estado: implementado
candado: revisor 2026-12-23T21:22Z
rama: claude/equipo-dev/158-participacion-en-aperturas
tipo: funcionalidad
epica: operadores
area: fullstack
prioridad: 3
fuente: ALCANCE.md O4 ([Refrag, rating explicado](https://refrag.gg/blog/refrag-rating-explained/))
archivos: frontend/src/participacionAperturas.js, frontend/src/participacionAperturas.test.js, frontend/src/pages/Operators.jsx, frontend/e2e/humo.spec.js, backend/tests/test_aggregates.py, docs/metricas.md, frontend/src/styles.css
turnos: po 20261222T1331Z-ci46UgC, arquitecto 20261223T1906Z-r6it12, dev 20261223T2027Z-r6it18

## PR

## Que gana quien usa la app

Saber en que porcentaje de tus rondas estuviste en el primer duelo (lo ganaste o lo perdiste), por lado y por operador: separa el operador con el que entras del que juegas de ancla. Hoy la app dice cuantas aperturas ganas, no cuantas veces te metes.

## Criterios de aceptacion

- [ ] Por lado y por operador: rondas jugadas, rondas con apertura (`opening_kill` o `opening_death` en tu `RoundPlayer`), participacion (rondas con apertura / rondas jugadas) y, de esas, cuantas ganaste (`opening_kill`). Calculado sobre las filas ya importadas, sin columnas nuevas ni migracion, con los filtros globales.
- [ ] Se muestra en Operadores: una columna «En la apertura» (participacion) en la tabla de operadores por lado, o un panel propio si la tabla ya no admite columnas (lo decide el Arquitecto); con la muestra minima de operador de `docs/metricas.md`.
- [ ] Una ronda en la que no jugaste o sin bajas cuenta en el denominador como jugada sin apertura; un teamkill como primera baja sigue la regla que ya usan `opening_kill` y `opening_death` (no se redefine).
- [ ] Test de backend con un fixture de un operador con 4 rondas: 1 apertura ganada, 1 perdida y 2 sin apertura, que fije 50 % de participacion y 1 de 2 ganadas; vitest o e2e que vea la columna o el panel con `seed_demo`.
- [ ] Fila nueva en `docs/metricas.md` («Participacion en aperturas»).

## Fuera de alcance

- La misma cuenta por mapa (idea O20 de `ALCANCE.md`).
- Clasificar el rol de la ronda (O2) o tocar el rating.
- Cambiar como se decide la apertura (`pydissect/stats.py`).

## Diseno

(arquitecto 20261223T1906Z-r6it12, sobre dev d4cb563f) Filtros duros: pasa. Solo frontend y docs: sin backend, red, POST,
dependencias, migracion ni `recompute`. Una forma obvia: sin arena ni consenso.

**Premisas revisadas.**
1. *El numero ya viaja.* `derive()` pone `opening_duels` (ganadas + perdidas) y `opening_duel_rate` (sobre `rounds`) en
   cada fila de `/api/operators/`; ninguna pantalla muestra la participacion. No se toca `aggregates.py`.
2. *«Ganadas de esas» ya es la columna Aperturas* (`opening_winrate`), pero hoy sale sin su muestra. La columna nueva va
   justo a su izquierda y lleva el `n`: «10% (4)» y al lado «0%» se leen juntas.
3. *Una ronda no puede sumar dos.* La apertura es un solo evento (`metrics.py`): el que mata tiene `opening_kill` y el que
   muere `opening_death`. En `seed_demo` hay 0 filas con los dos.
4. *La pagina ya pide `/operators/` sin el filtro de operador* (`sinOperador`) y con `min_rounds=1`: las filas de un lado
   suman todas tus rondas de ese lado con operador conocido, asi que el total sale de sumarlas, sin otra consulta.

**Regla** (va a `metricas.md`). Participacion en aperturas = rondas con `opening_kill` u `opening_death` tuyo / rondas
jugadas con ese operador en ese lado, con los filtros activos. Sin bajas o con la apertura entre otros, la ronda cuenta
en el denominador. Un teamkill como primera baja cuenta, como en *Duelos de apertura*. Total del lado = suma de
aperturas / suma de rondas de sus filas: ponderado, nunca promedio de porcentajes.

**Muestra (statistical-analysis).** Con 12 rondas (el minimo de Operador en `metricas.md`) un 30 % tiene ±13 puntos de
error estandar: alcanza para separar al que entra del que ancla, no para ordenar parecidos. Bajo 12 rondas la celda lleva
`*` y la tabla una nota; no se oculta. Sin color ni delta contra el lado: entrar mas no es mejor ni peor.

**Archivos:**
- `frontend/src/participacionAperturas.js` + `.test.js`: `OPERADOR_MIN_RONDAS = 12`; `pocasRondas(row)` (`0 < rounds <
  12`); `celdaParticipacion(row)` -> «10% (4)» con `Math.round`, «0% (0)» sin aperturas, «—» sin `opening_duel_rate`;
  `textoParticipacion(rows)` -> «Estuviste en el primer duelo en 22 de tus 116 rondas (19%) y ganaste 9 de esos 22.»,
  con `opening_kills` sumado, sin la segunda mitad si son 0 y `''` sin rondas. Vitest: redondeo, 11 y 12 rondas, cero
  aperturas, el total ponderado con dos filas de tamaño muy distinto (2 de 2 y 0 de 98 da 2%, no 50%), lista vacia.
- `frontend/src/pages/Operators.jsx`: en `Table`, antes de `opening_winrate`, `{key: 'opening_duel_rate', label: 'En la
  apertura', help, render, csv}`; `render` es la celda mas `<span className="dim muestra-chica">*</span>`, y `csv` el
  mismo texto sin `*`. `help`: «En cuántas de tus rondas con ese operador estuviste en el primer duelo, ganado o perdido.
  Entre paréntesis, cuántas son.» A `Aperturas` se le agrega `help`: «De esas aperturas, cuántas ganaste.» El texto de
  `textoParticipacion` va como `note` sobre la tabla en los paneles Ataque y Defensa (no en «Todos»), y debajo, si
  alguna fila lleva `*`: «* menos de 12 rondas con ese operador: puede ser varianza.»
- `frontend/e2e/humo.spec.js`: `Operadores muestra cuánto entras en la apertura`, con el patron `col(nombre)` de
  «Operadores muestra con quien mueres solo» (cabecera por nombre, no por indice): la celda de Ash contra la API («10% (4)»
  hoy), la nota de Ataque con los totales sumados de la API, y consola limpia.
- `backend/tests/test_aggregates.py`: `test_participacion_en_aperturas_por_operador`: un operador con 4 rondas (1 ganada, 1
  perdida, 2 sin apertura) da `opening_duels` 2, `opening_duel_rate` 50.0 y `opening_winrate` 50.0. Nace en verde porque
  fija lo que ya existe: el dev lo comprueba con una mutacion (dividir por `duels`) y lo anota.
- `docs/metricas.md`: fila **Participación en aperturas** debajo de **Aperturas ganadas %**, con la regla; en `## Muestra
  minima`, «Participación en aperturas | 12 rondas con ese operador: no se oculta, se avisa con * |».

**Orden:** test de Django -> vitest en rojo -> helper -> columna y notas -> e2e -> `metricas.md`.

**Puede romperse:** «Operadores muestra presencia y delta» usa `nth(3)` y `nth(5)`: la columna nueva va despues, no los
mueve. La tabla ya desborda en pantallas chicas y se desplaza con teclado; mirar que a 1280 px no empiece a hacerlo y, si
pasa, anotarlo (no quitar columnas).

**Verificacion manual:** `seed_demo` + `runserver`, `/operadores`: Ash «10% (4)», Zofia «36% (14)» con Aperturas 64%; la nota
de Ataque dice 22 de 116 y la de Defensa 20 de 87.

Skills: no aplica (columna con precedente `muertesSolo.js`).
Skills del repo: statistical-analysis (denominador = rondas jugadas, total ponderado, `n` en la celda, aviso bajo 12, sin veredicto), testing-strategy (regla en `TestCase`, textos y bordes en vitest, la columna en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2027Z-r6it18, sobre dev eec15565) El diseno completo, sin tocar `aggregates.py`, migracion ni `recompute`.

**Criterio -> prueba:**
- Rondas, aperturas, participacion y ganadas por lado y operador, con los filtros: `test_participacion_en_aperturas_por_
  operador` (4 rondas: 50 % y 1 de 2) y `participacionAperturas.test.js` (10).
- Columna «En la apertura» a la izquierda de «Aperturas», nota con el total del lado y `*` bajo 12 rondas: e2e «Operadores
  muestra cuánto entras en la apertura» (cada celda de Ataque y la nota contra la API; con `?session=0`, los asteriscos).
- Rondas sin apertura en el denominador: el mismo test de Django, con un operador de 4 rondas y ninguna apertura (0 %).
  El teamkill no se redefine: la columna lee `opening_kill` y `opening_death`.
- Filas **Participación en aperturas** en `metricas.md`: definicion y muestra minima.

**Vistos en rojo.** Vitest sin el modulo; el e2e con la pagina anterior (falta la columna). El test de Django nace en
verde, como avisa el diseno, asi que se probo con mutaciones: dividir por `duels` cae (100 en vez de 50). Con el fixture
del criterio, devolver `opening_winrate` pasaba igual (los dos dan 50): por eso se agrego el operador sin aperturas (0 % y
nulo), que los separa.

**Desvios del diseno:**
- `styles.css` (fuera de `archivos:`): la columna nueva llevaba la tabla a 1393 px y dejaba cortada «vs. resto» tambien a
  1440 y 1920 px (la caja mide 1326). Las cabeceras de estas tablas pueden partirse (`.cabeceras-partibles`): entra entera a
  1440 px, lo fija el e2e. A 1280 px se desplaza, como el diseno preveia.
- Un solo duelo va en singular («y lo ganaste» o «y lo perdiste»): «1 de esos 1» no se entiende.
- El `*` lleva `title` («Menos de 12 rondas»), como los de Compañeros.

Comprobado en Chromium sobre `seed_demo`: Ash «10% (4)», Zofia «36% (14)»; Ataque 22 de 116, Defensa 20 de 87. Con el mapa
Border, ordenar por la columna en los dos sentidos y bajar el CSV («0% (0)») dan lo que se ve; consola limpia.

`verificar.sh`: VERDE 310a64137 (1597 tests backend, 573 vitest, 183 e2e).

Skills: click-path-audit (de turno, skillsf99: ordenar, filtrar por sesion y descargar, seguidos hasta su resultado).
Skills del repo: test-driven-development (rojo antes del codigo), modern-web-guidance (`accessibility`: el aviso no vive solo
en `title`, va tambien en la nota), ux-copy (nota y ayudas en los terminos de la app), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

## QA

## Para el humano

(nada)
