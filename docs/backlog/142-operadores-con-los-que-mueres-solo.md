# 142. Operadores con los que mueres solo

estado: en curso 2026-12-22
candado: dev 2026-12-22T01:46Z
rama: claude/equipo-dev/142-operadores-con-los-que-mueres-solo
tipo: funcionalidad
epica: operadores
area: fullstack
prioridad: 3
fuente: ALCANCE.md O9 (`by_operator` ya devuelve `untraded_death_pct` por `derive`, pero la tabla de Operadores no lo muestra)
archivos: backend/replays/analytics/aggregates.py (by_operator), backend/tests/test_operadores_mueres_solo.py, frontend/src/muertesSolo.js, frontend/src/muertesSolo.test.js, frontend/src/pages/Operators.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261221T2046Z-crmpqE6, dev 20261222T0123Z-ciYoKui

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

## Revision

## QA

## Para el humano

(nada)
