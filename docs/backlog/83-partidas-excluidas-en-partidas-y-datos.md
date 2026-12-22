# 83. Partidas excluidas a la vista en Partidas y en Datos

estado: entregado
candado: -
rama: claude/equipo-dev/83-partidas-excluidas-en-partidas-y-datos
tipo: funcionalidad
epica: datos
area: fullstack
prioridad: 3
fuente: tramo 2 de la ficha 79 (G2 de ALCANCE.md), partida por el arquitecto 20261105T0349Z-cCqeUqM porque el total (~630 lineas) no entra en un turno de Dev
archivos: backend/replays/views.py (import_status), frontend/src/pages/Matches.jsx, frontend/src/pages/Datos.jsx, backend/tests/test_excluir_partida.py, frontend/e2e/partidas-excluidas.spec.js, docs/metricas.md
turnos: arquitecto 20261105T0349Z-cCqeUqM, arquitecto 20261105T1303Z-cfek47z, dev 20261221T2020Z-crmpqE6, revisor 20261222T0031Z-c9P6Dh3, qa 20261222T0123Z-ciYoKui, release 20261222T0123Z-ciYoKui

**Implementar despues de que #79 se mergee**: usa su columna `Match.excluded`,
el campo `"excluded"` de `/api/matches/`, el POST y el e2e
`partidas-excluidas.spec.js`.

## PR

Titulo: `[equipo-dev][frontend] Partidas excluidas a la vista en Partidas y en Datos`

### Que cambia

Una partida excluida ahora se ve fuera de su detalle: la fila de Partidas lleva el chip
"excluida" junto a la fecha, y Datos la lista en el panel "Fuera de tus números", con enlace
para volver a contarla. Ninguna queda olvidada fuera de tus números.

### Por que esto y no otra cosa

Ficha 83, tramo 2 de la 79 (G2 de `ALCANCE.md`). La lista va en `/api/import/status/`, que
Datos ya lee: sin ruta nueva, sin POST nuevo y sin migracion. El CSV de Partidas no cambia.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE d75cc575d, 1456 tests backend, 472 vitest, 125 e2e.
- Tests nuevos: `test_import_status_lista_las_excluidas` (orden, campos, etiqueta de version
  igual a `/api/matches/`, marcador) y `test_import_status_sin_excluidas_da_lista_vacia`; e2e
  `partidas-excluidas.spec.js` con el chip, el enlace de Datos y la vuelta atras.
- QA: API con base vacia y sembrada, bordes en 200, pantallas en Chromium con teclado y
  contraste, mutacion sobre los tests nuevos, chunk inicial igual a dev.
- OMC: Implementacion `plan=— · revisión=0 hallazgos · verificación=—`; Revision `plan=— ·
  revisión=2 LOW (0 arreglados, confirmados) · verificación=—`; QA `plan=— · revisión=— ·
  verificación=PASS`.
- Skills del repo: test-driven-development, ux-copy, omc, accessibility-review,
  verification-before-completion.

### Riesgos y lo que no entra

Sin migracion ni `recompute`. Quedan dos LOW de la revision: si `/api/import/status/` falla, el
panel dice "Cargando…" para siempre; y el test deja un directorio vacio en `/tmp` por corrida.
Fuera de alcance: excluir desde Partidas o Datos, un filtro `?excluded=` y la cuenta en la topbar.

### Como probarlo en 2 minutos

```
cd backend; python manage.py runserver
```
En una partida, "Excluir de tus números"; en `/partidas` su fila muestra "excluida" (y el CSV
del boton no cambia); en `/datos`, "Fuera de tus números" la lista; su enlace lleva al detalle,
y "Volver a contarla" la saca de Datos y quita el chip.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Con la 79, una partida excluida deja de contar, pero solo se nota desde su
detalle. Con este tramo, la fila de Partidas lleva el chip "excluida" y Datos
lista todas las que sacaste, cada una con su enlace para volver a contarla.
Asi ninguna queda olvidada fuera de tus números.

## Criterios de aceptacion

- [ ] La fila de una partida excluida en Partidas muestra el chip "excluida"
      junto a la fecha, dentro del `render` de `played_at`. El CSV del boton de
      Partidas queda byte a byte igual, porque `celdaCsv` (ui.jsx:85) exporta
      `row[col.key]`.
- [ ] `GET /api/import/status/` suma
      `"excluded": [{"id", "played_at", "map", "score"}]`, ordenado por
      `-played_at` y con la etiqueta de version (`etiquetas_de_mapas(...,
      incluir_excluidas=True)`). Lleva el test
      `test_import_status_lista_las_excluidas` en `test_excluir_partida.py`.
- [ ] En Datos, el panel "Fuera de tus números" (hint: "No cuentan en ningún
      agregado; se vuelven a contar desde su detalle.") muestra Cuándo (link a
      `/partidas/<id>`), Mapa y Marcador. Si no hay ninguna, dice "Ninguna
      partida excluida.".
- [ ] El e2e `partidas-excluidas.spec.js` suma dos pasos con la partida
      excluida: el chip en `/partidas` y el link en `/datos`. La consola tiene
      que quedar limpia.

## Fuera de alcance

- Excluir desde Partidas o desde Datos: el boton vive en el detalle.
- Un filtro `?excluded=` en el listado.
- Que la topbar diga "· N excluidas".

## Diseno

(arquitecto 20261105T1303Z-cfek47z, revalidado por 20261105T1547Z-cDskDBu) `import_status`
suma `excluded` (id, played_at, map con etiqueta de version, score), de la mas nueva a la mas
vieja; Partidas pinta el chip dentro del `render` de `played_at`, sin `csv:`; Datos suma el panel
"Fuera de tus números" al final; dos tests en `test_excluir_partida.py`, pasos 3b, 3c y 5b del
e2e y la frase de `metricas.md`. Sin migracion, ruta ni POST nuevos. Detalle en `git log`.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261221T2020Z-crmpqE6, sobre dev 8bbdb0c, con la 79 ya mergeada)

Quedo el diseno completo, sin desvios de logica:

- `views.py`, `import_status`: `"excluded"` con `id`, `played_at`
  (`isoformat`, como `match_list`), `map` (`etiquetas_de_mapas(...,
  incluir_excluidas=True)`) y `score`, de la mas nueva a la mas vieja.
  `import-status` sigue en `NO_AGREGADOS`.
- `Matches.jsx`: chip "excluida" junto a la fecha, sin `csv:` en la columna
  (el CSV exporta `row.played_at` y queda igual).
- `Datos.jsx`: panel "Fuera de tus números" al final, con `COLUMNAS_EXCLUIDAS`
  junto a `COLUMNAS_VERSIONES` (unico desvio: constante de modulo como la
  vecina, en vez de columnas en linea) y `empty` que distingue "Cargando…" de
  "Ninguna partida excluida.".
- e2e `partidas-excluidas.spec.js`: pasos 3b (chip solo en esa fila), 3c
  (enlace de Datos al detalle, con "Volver a contarla") y 5b (Datos vacio y
  sin chips), con `networkidle` antes de cada salida para no abortar
  requests; consola limpia.
- `docs/metricas.md`: la frase de partidas excluidas, como pedia el diseno.

TDD: `ExcluidasEnDatosTests` (2 tests) en rojo antes del codigo
(`KeyError: 'excluded'`, errors=2), verdes despues.

Revision ciega (eje de estandares, `revision.md`; el tipo
`omc-code-reviewer` no existe en la sesion: fallback con su archivo de
agente): aprobar, sin hallazgos.

Verificacion: `verificar.sh` VERDE 136eebe8f en 242s (1443 tests backend,
468 vitest, 124 e2e).

Skills: no aplica (Panel y DataTable existentes).
Skills del repo: test-driven-development (rojo visto en Django), ux-copy (textos del diseno; "Cargando…" con elipsis como "Cargando partidas…"), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=0 hallazgos · verificación=—

## Revision 2026-12-22 sobre 451e7bf

(revisor 20261222T0031Z-c9P6Dh3) Veredicto: aprobar. `verificar.sh` VERDE 451e7bf7d (1456
backend, 472 vitest, 125 e2e). Hallazgos, ambos LOW y sin arreglar: `Datos.jsx:323` dice
"Cargando…" para siempre si `/api/import/status/` falla; `test_excluir_partida.py:500` deja un
directorio vacio en `/tmp` por corrida. Detalle en `git log`.
OMC: plan=— · revisión=2 LOW (0 arreglados, confirmados) · verificación=—

## QA 2026-12-22 sobre d75cc575

(qa 20261222T0123Z-ciYoKui; la rama ya trae `origin/dev` 0e8d064)

Veredicto: `aprobado`.

- `check.sh` completo: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --`
  -> `VERDE d75cc575d en 282s: 1456 tests backend, 472 vitest, 125 e2e`, salida 0.
- API, base vacia (`SQLITE_PATH=<tmp>/db.sqlite3 REPLAY_DIR=<tmp>/rec python3 manage.py migrate`,
  `runserver`): `curl -s localhost:8000/api/import/status/` -> `"excluded": []`.
- API, base sembrada con `factories.make_match` (A Bank `map_id=1` excluida, C Bank `map_id=2`,
  B Club House excluida, D Oregon 0-0): `excluded` = `[{id 3, 2026-09-01T22:00:00, "Club House",
  "4-2"}, {id 1, 2026-09-01T20:00:00, "Bank (id 1)", "4-2"}]`; la misma etiqueta "Bank (id 1)"
  que `/api/matches/`. Bordes `?until=foo`, `?page=-1`, `?map=`, `?excluded=1` en
  `/api/matches/` y `/api/import/status/`: 200 en todos.
- Pantallas en Chromium (Playwright, script en el scratchpad, base sembrada): `/partidas` con 2
  chips "excluida" (title "No cuenta en tus números", contraste 12.92:1); `/datos`, panel
  "Fuera de tus números" con `h2` y 2 enlaces; Tab llega al primero (19 tabs), Enter abre
  `/partidas/3` con "Volver a contarla"; al volver a contarla, el panel queda con 1 enlace.
  Consola limpia.
- Accesibilidad (skill `accessibility-review`): teclado, nombre y rol, y contraste del chip
  bien; sin Critical ni Major en lo que agrega la ficha.
- Con `/api/import/status/` forzado a 500, el panel dice "Cargando…" para siempre: es el LOW
  que ya confirmo la revision; no rompe un criterio.
- Mutacion: `order_by("played_at")` -> `ExcluidasEnDatosTests` FAILED (failures=1); sin
  `excluded=True` -> FAILED (failures=2). Codigo restaurado.
- Chunk inicial de `vite build`: 200.38 kB en dev y en la rama (no crece).
- Sin migracion, parser, Electron ni `.ps1`: nada para verificar en el PC aparte de lo del diseno.
- `omc-verifier` (receta 3, subagente con su archivo de agente): PASS, 4 de 4 criterios
  VERIFIED; anota el LOW de arriba y que el CSV byte a byte lo cuida el codigo, sin vitest.

Skills: no aplica.
Skills del repo: accessibility-review (teclado, rol y contraste medidos: 0 hallazgos nuevos), verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS

## Verificar en el PC

## Para el humano
