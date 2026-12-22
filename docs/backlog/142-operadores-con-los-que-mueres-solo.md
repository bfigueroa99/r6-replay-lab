# 142. Operadores con los que mueres solo

estado: aprobado
candado: release 2026-12-22T03:09Z
rama: claude/equipo-dev/142-operadores-con-los-que-mueres-solo
tipo: funcionalidad
epica: operadores
area: fullstack
prioridad: 3
fuente: ALCANCE.md O9 (`by_operator` ya devuelve `untraded_death_pct` por `derive`, pero la tabla de Operadores no lo muestra)
archivos: backend/replays/analytics/aggregates.py (by_operator), backend/tests/test_operadores_mueres_solo.py, frontend/src/muertesSolo.js, frontend/src/muertesSolo.test.js, frontend/src/pages/Operators.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261221T2046Z-crmpqE6, dev 20261222T0123Z-ciYoKui, revisor 20261222T0245Z-c94dc9R, qa 20261222T0302Z-c6mrFb2

## PR

## Que gana quien usa la app

En Operadores, por operador, que parte de tus muertes con el nadie las vengo,
contra la misma tasa con tus otros operadores del mismo lado: un roamer o un
flanco que te deja morir aislado se ve aunque su K/D cuadre.

## Criterios de aceptacion

- [ ] `/api/operators/` (o el endpoint que ya usa la tabla) trae por
      operador `deaths`, `untraded_deaths` y `untraded_death_pct` (la misma
      regla de `untraded_death` que el Inicio) y `rest_untraded_death_pct`:
      la tasa de tus muertes con los demas operadores de ese lado, con los
      mismos filtros. Test con dos operadores del mismo lado.
- [ ] Un operador sin muertes queda con la tasa nula, no 0 %. Test.
- [ ] La tabla de Operadores suma la columna "Mueres solo" (`NN %` con el
      `n` de muertes en la ayuda o en la celda) y la diferencia contra el
      resto; ordenable y en el CSV. Logica de la celda en un helper con
      vitest si no es trivial.
- [ ] e2e: la columna aparece sobre `seed_demo` con el valor de la API y la
      consola limpia.
- [ ] Fila nueva en `docs/metricas.md` (o la de **Muertes sin trade**
      ampliada) que diga que ahora tambien va por operador.

## Fuera de alcance

- Señal del Coach con este dato.
- Partirlo por mapa.

## Diseno

(arquitecto 20261221T2046Z-crmpqE6, sobre dev 8bbdb0c) Filtros duros: pasa
(`RoundPlayer.untraded_death` y `died`, que ya se guardan al importar; sin
red, sin dependencias, sin POST, sin migracion ni `recompute`). Una sola
forma obvia, con precedente en el mismo `by_operator` (presencia y delta
contra el lado): sin consenso ni arena.

**Regla** (`statistical-analysis`): por fila (operador, lado),
`untraded_death_pct` = muertes sin trade / muertes con ese operador (ya sale
de `derive`). El resto: mismas cuentas de **tus demas operadores de ese
lado** = (sin trade del lado - las de la fila) / (muertes del lado - las de la
fila), con la base del lado contada antes de `min_rounds` como hace
Presencia (ocultar una fila no mueve las demas). Ponderado por muertes, no
promedio de porcentajes. `untraded_death_delta` = fila - resto, en puntos, con
`_delta`. Nulos: la fila sin muertes -> tasa nula; el resto sin muertes (un
solo operador en ese lado) -> `rest_untraded_death_pct` y delta nulos.
Muestra: la celda lleva el `n` de muertes; sin umbral propio (la tabla ya
tiene "Muestra minima" de rondas).

**Archivos:**
- `backend/replays/analytics/aggregates.py`, `by_operator`: el `annotate` de
  `lados` suma `deaths=Count("id", filter=Q(died=True))` y
  `untraded_deaths=Count("id", filter=Q(untraded_death=True))` (la misma
  definicion que `AGGREGATES["untraded_deaths"]`, linea ~239); en el loop,
  `row["rest_untraded_death_pct"]` y `row["untraded_death_delta"]`. Sin
  consultas nuevas: es la misma consulta de `lados`. Confirmar que la fila ya
  trae `deaths` y `untraded_deaths` crudos (`AGGREGATES`); si `derive` no deja
  `untraded_deaths` en la fila, leerlo antes de `derive` o recalcularlo con
  `untraded_death_pct * deaths` NO (redondeo): sumar `untraded_deaths` a lo
  que `derive` conserva.
- `backend/tests/test_operadores_mueres_solo.py` (nuevo, `factories.py`):
  `test_la_tasa_del_resto_es_la_de_tus_otros_operadores_del_lado` (Ash 4
  muertes, 3 sin trade; Sledge 2 muertes, 0 sin trade, mismo lado: Ash 75 %
  contra resto 0 %, delta +75.0; Sledge 0 % contra 75 %);
  `test_un_operador_sin_muertes_queda_con_tasa_nula`;
  `test_un_solo_operador_en_el_lado_deja_el_resto_nulo`;
  `test_el_resto_no_mezcla_lados` (un defensor no entra al resto de un
  atacante); `test_el_resto_se_cuenta_antes_de_la_muestra_minima` (con
  `min_rounds` que oculta a Sledge, el resto de Ash sigue siendo el mismo);
  `test_los_filtros_globales_aplican` (filtro de mapa); y
  `assertNumQueries` igual al de hoy en `/api/operators/`.
- `frontend/src/pages/Operators.jsx`, la tabla principal (linea ~91): dos
  columnas despues de "KST": `{ key: 'untraded_death_pct', label: 'Mueres
  solo', help: 'De tus muertes con ese operador, cuántas nadie vengó.' }`
  con `render` "NN % (de n)" via un helper, y `{ key: 'untraded_death_delta',
  label: 'vs resto', help: 'Contra tus otros operadores de ese lado; en
  verde si mueres solo menos.' }` con el chip win/loss invertido (menos es
  mejor) y "—" nulo. CSV: las dos claves planas (sin `csv:` especial).
- `frontend/src/muertesSolo.js` + `muertesSolo.test.js`: `celdaMueresSolo(row)`
  ("—" sin muertes; "75% (de 4)") y `claseContraResto(delta)` (`win` si
  delta < 0, `loss` si > 0, nada en 0 o nulo); vitest de los cuatro casos.
- `frontend/e2e/humo.spec.js`, dentro de "Operadores muestra presencia y
  delta" (linea 144) o un test nuevo a su lado: las dos columnas por nombre
  de cabecera, la celda de la primera fila igual a lo que da
  `/api/operators/` (leido por `request.get`, no escrito a mano) y consola
  limpia.
- `docs/metricas.md`: fila **Mueres solo** debajo de **vs. tu lado**, con la
  regla del resto (mismo lado, antes del minimo, ponderado por muertes) y
  que la base es la de **Muerte sin trade**.

**Orden:** tests Django (rojo) -> `by_operator` -> vitest (rojo) -> helper ->
columnas -> e2e -> `metricas.md` -> `check.sh`.

**Puede romperse:** tests que comparan el dict entero de `by_operator`
(`git grep "by_operator(" backend/tests`): suman dos claves; la tabla ya es
ancha en 390 px (scroll horizontal existente). `Operators.jsx` no lo toca
ninguna rama abierta (139: Trends; 83: Matches/Datos; 109: Teammates).

**Verificacion manual:** Operadores sobre la base real: un roamer de defensa
con "Mueres solo" alto y su "vs resto" en rojo; la suma no cambia la
presencia ni el delta de winrate.

Skills: no aplica (columna en una tabla existente).
Skills del repo: statistical-analysis (tasa sobre muertes, resto ponderado por muertes y contado antes del minimo, nulos explicitos), testing-strategy (regla en Django, celda en vitest, columna contra la API en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T0123Z-ciYoKui, sobre dev c6a94dd)

Quedo el diseno completo, sin desvios de regla:

- `aggregates.by_operator`: el `annotate` de `lados` suma `deaths` y `untraded_deaths` (las mismas
  expresiones de `AGGREGATES`, sin consultas nuevas); por fila, `rest_untraded_death_pct` =
  (sin trade del lado - las de la fila) / (muertes del lado - las de la fila), contado antes de
  `min_rounds`, y `untraded_death_delta` con `_delta`. `deaths`, `untraded_deaths` y
  `untraded_death_pct` ya venian en la fila (`derive` no los quita). Nulos: fila sin muertes ->
  tasa y delta nulos; resto sin muertes -> resto y delta nulos.
- `muertesSolo.js` + vitest: `celdaMueresSolo` ("75% (de 4)" o "—") y `claseContraResto` (al
  reves que el winrate, redondeando antes como `DeltaLado`).
- `Operators.jsx`: columnas "Mueres solo" y "vs. resto" al final de la tabla principal (despues de
  KST), ordenables; el CSV trae las claves planas (`untraded_deaths`,
  `rest_untraded_death_pct`, `untraded_death_delta`). Componente `ContraResto` junto a `DeltaLado`.
- e2e "Operadores muestra con quien mueres solo": las dos cabeceras, y la fila de Ash en Ataque
  igual a lo que da `/api/operators/` (seed: "90% (de 39)"), consola limpia.
- `docs/metricas.md`: fila **Mueres solo** debajo de **vs. tu lado**.

Desvios: (1) la etiqueta es "vs. resto" (con punto, como "vs. tu lado"); (2) un test mas que el
diseno, `test_el_resto_pondera_por_muertes` (resto 1 de 4 = 25 %, no el promedio de 100 % y 0 %);
(3) el `assertNumQueries` va como comparacion de una contra varias filas (`CaptureQueriesContext`,
como el test de la 140), no contra un numero fijo.

TDD: `tests.test_operadores_mueres_solo` en rojo antes del codigo (errors=8,
`KeyError: 'rest_untraded_death_pct'`); vitest en rojo (`Failed to load url ./muertesSolo.js`).
El primer `check.sh` salio ROJO en el e2e nuevo: `allInnerTexts()` devuelve las cabeceras en
mayusculas (`text-transform`) y la busqueda de columna daba -1; se busca por `textContent` y el
indice se afirma mayor que 0.

Revision ciega (eje de estandares, `revision.md`; el tipo `omc-code-reviewer` no existe en la
sesion: subagente con su archivo de agente): aprobar, 3 LOW. Corregidos: la fila de
`metricas.md` dice que con filtro de operador el resto queda vacio; un comentario decia "vs resto".
Sin corregir: el e2e calcula el signo de "vs. resto" con el mismo redondeo que la pagina (sigue
detectando columnas movidas y un render roto).

Verificacion: `verificar.sh` VERDE 94245fe03 en 236s (1465 tests backend, 479 vitest, 126 e2e).

Skills: no aplica (columnas en una tabla existente).
Skills del repo: test-driven-development (rojo visto en Django y vitest), modern-web-guidance (guides/accessibility/accessibility.md: el chip lleva signo y numero, no solo color), ux-copy (ayudas en voseo neutro y con tildes, como las vecinas), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=3 LOW (2 arreglados) · verificación=—

## Revision 2026-12-22 sobre 601e1db

(revisor 20261222T0245Z-c94dc9R; la rama con `origin/dev` c434891 fusionado, sin conflicto)

Veredicto: aprobar -> `revisado`.

Partida en verde: `verificar.sh` VERDE 601e1db6f en 193s (1472 tests backend, 485 vitest, 130 e2e).

Revision a ciegas sobre `git diff origin/dev...HEAD -- . ':(exclude)docs/backlog'` (7 archivos,
+248), en dos ejes (el tipo `omc-code-reviewer` no existe en la sesion: subagentes con su archivo
de agente). Estandares: aprobar, sin hallazgos (2 notas LOW que no son defectos). Intencion (contra
Que gana, Criterios y Fuera de alcance): aprobar, 2 LOW. Seguridad: no aplica (un GET que ya
existia; sin `externo/`, `.rec`, POST, rutas, Electron ni dependencias). Los subagentes corrieron
`test_operadores_mueres_solo` (9 OK) y `muertesSolo.test.js` (7 OK).

Confirmados por el lider (leidos en el codigo), todos LOW, ninguno bloquea:
- [test] `frontend/e2e/humo.spec.js:220-222`: la celda «vs. resto» se compara con un texto que el
  e2e arma con el mismo redondeo que `ContraResto`; si ese redondeo se rompe en los dos lados, el e2e
  sigue verde. La celda «Mueres solo» si se compara contra la API. Arreglo: fijar el valor de
  `seed_demo` o importar el helper.
- [regla] `frontend/src/pages/Operators.jsx:141`: «vs. resto» no dice sobre cuantas muertes del
  resto se calcula; un resto de 2 muertes da ±75 en color fuerte (lo muestra
  `test_la_tasa_del_resto_es_la_de_tus_otros_operadores_del_lado`). Arreglo: el n del resto en el
  `title` o en la ayuda, o una ficha aparte.
- [estilo] `Operators.jsx:269-279`: `ContraResto` repite el `Math.round(valor) || 0` de
  `claseContraResto` (copia el patron de `DeltaLado`).
- [formato] «vs. resto» resta valores redondeados en distinto punto (fila en la celda, delta a 1
  decimal en el backend): puede no ser la resta exacta de lo que se ve; igual que «vs. tu lado».

Ficha: los 5 criterios cubiertos (API con `deaths`, `untraded_deaths`, `untraded_death_pct` y el
resto ponderado por muertes antes de la muestra minima, con tests de lado, filtros y consultas;
tasa nula sin muertes; columna con su n, ordenable y en el CSV, helper con vitest; e2e sobre
`seed_demo` con la consola limpia; fila **Mueres solo** en `docs/metricas.md`). Fuera de alcance
respetado. Identificadores sin tildes, UI con tildes, sin `print` ni `console.log`.

Skills del repo: omc (receta 2: estandares e intencion a ciegas; 4 LOW confirmados), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=4 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre 5aa5c857c

(qa 20261222T0302Z-c6mrFb2; la rama ya contiene `origin/dev` c434891)

Veredicto: `aprobado`. Ningun criterio falla.

- Puerta: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --` -> salida 0,
  `VERDE 5aa5c857c en 235s: 1472 tests backend, 485 vitest, 130 e2e`.
- API sobre base vacia y sembrada (`seed_demo`, 29 partidas): `R6_ENV_FILE=<env con DATA_DIR>
  python manage.py runserver` y `curl /api/operators/` con `""`, `?until=foo`, `?page=-1`, `?map=`,
  `?min_rounds=99999`, `?min_rounds=-3`, `?operator=Ash`, `?map=nomapa`: todo 200. Vacia ->
  `{"operators": []}`. Con `?operator=Ash` el resto y el delta quedan nulos (no hay otro operador).
- Valores recalculados a mano desde `RoundPlayer` (`is_me=True`): Ash murio 39, sin trade 35; lado
  Ataque 98/90, Defensa 75/70. Resto de Ash = (90-35)/(98-39) = 93.2 % = API; delta 89.7-93.2 = -3.5
  = API. Las 6 filas recalculadas desde sus cuentas coinciden (p. ej. Mute 100.0 contra 91.4, +8.6).
- `validate-data` sobre la fila **Mueres solo** de `metricas.md`: division por cero cubierta (nulo,
  no 0 %), ponderado por muertes (no promedio de promedios), la tasa lleva su `n`; el resto no
  muestra el suyo (ya anotado LOW por la revision).
- Chunk inicial de `vite build`: `index-*.js` 200495 bytes en dev y en la rama (+0 %); el chunk
  diferido de Operadores 10474 -> 11275 bytes.
- `accessibility-review` en Chromium (Playwright, base sembrada, `/operadores`): las dos cabeceras
  son botones con nombre propio; Tab llega a «Mueres solo», Enter ordena (`aria-sort=descending`);
  foco visible (contorno solido 2px); el chip «vs. resto» lleva signo y numero (no solo color);
  contraste del chip verde sobre su fondo ~5.9:1 y de la celda 14.2:1; consola sin errores.
  Sin Critical ni Major.
- Mutacion: el resto con la fila adentro -> `tests.test_operadores_mueres_solo` FAILED (8); el
  delta con el signo al reves -> FAILED (4); `claseContraResto` con colores invertidos -> vitest 2
  de 7 fallan; `celdaMueresSolo` sin el guion del nulo -> 1 de 7 falla. Sin mutar: 9 OK y 7 OK.
- Receta 3 de OMC (`omc-verifier`; el tipo no existe en la sesion: subagente con su archivo de
  agente): PASS, los 5 criterios VERIFIED, confianza alta.

Sin migracion, `recompute`, parser, Electron ni `.ps1`: no hay `## Verificar en el PC`.

Skills del repo: accessibility-review (0 Critical, 0 Major), validate-data (6 filas recalculadas,
todas iguales), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
