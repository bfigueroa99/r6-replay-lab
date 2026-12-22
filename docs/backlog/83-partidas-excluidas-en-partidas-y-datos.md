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

(arquitecto 20261105T1303Z-cfek47z, sobre dev 696c79d y el diseno de la 79.
Ficha chica y de una forma obvia: sin consenso ni arena.)

**Implementar despues de que la 79 se mergee.** Usa su columna
`Match.excluded`, `make_match(excluded=)`, el kwarg
`etiquetas_de_mapas(..., incluir_excluidas=True)`, el campo `"excluded"` de
cada fila de `/api/matches/` y el e2e `partidas-excluidas.spec.js`. Sin la 79
en dev esta ficha no compila: el Dev no la reclama antes. Comparte
`views.py` con la 79 (otra funcion) y `Datos.jsx` con la 81 si su barrido de
tildes llega ahi: choques de contexto, no de logica.

Sin migracion, sin ruta nueva, sin POST nuevo: `import-status` ya esta en
`NO_AGREGADOS` del test `test_toda_ruta_esta_clasificada` de la 79 (es
inventario), y sigue ahi. Sin numero nuevo: no hay fila nueva en la tabla de
`docs/metricas.md`, solo dos frases en el parrafo de partidas excluidas.

### Archivos y por que

**`backend/replays/views.py`, `import_status`** (hoy linea 831). Datos ya pide
`/api/import/status/` (inventario de la base); sumar ahi la lista evita una
ruta y un `useApi` mas. Antes del `return`:

```python
    # inventario, no agregado: las excluidas se listan para poder volver a contarlas
    excluidas = list(Match.objects.filter(excluded=True).order_by("-played_at"))
    etiquetas = agg.etiquetas_de_mapas({m.map_slug for m in excluidas}, incluir_excluidas=True)
```

y en el dict, despues de `"pending"`:

```python
            "excluded": [
                {
                    "id": m.pk,
                    "played_at": m.played_at.isoformat(),
                    "map": etiquetas.get((m.map_slug, m.map_id), m.map_name),
                    "score": f"{m.my_score}-{m.opponent_score}",
                }
                for m in excluidas
            ],
```

`played_at` con el mismo formato que `match_list` (el front corta con
`slice(0, 16)`). Sin tope: son las que el usuario marco a mano. Con el set
vacio, `etiquetas_de_mapas` filtra `map_slug__in=[]` y no lee nada.

**`frontend/src/pages/Matches.jsx`**, columna `played_at` (hoy linea 92). El
`render` pasa a:

```jsx
render: (row) => (
  <>
    <Link to={`/partidas/${row.id}`}>{row.played_at.slice(0, 16).replace('T', ' ')}</Link>
    {row.excluded ? (
      <>
        {' '}
        <span className="chip" title="No cuenta en tus números">excluida</span>
      </>
    ) : null}
  </>
),
```

Sin `csv:` en la columna: `celdaCsv` (`ui.jsx:85`) exporta `row.played_at`,
asi que el CSV de Partidas queda byte a byte igual. Orden por `played_at`
igual.

**`frontend/src/pages/Datos.jsx`**: panel nuevo al final, despues de
"Importacion" (lo de arriba sigue en el mismo lugar, y los e2e de Datos lo
buscan por texto):

```jsx
<Panel
  title="Fuera de tus números"
  hint="No cuentan en ningún agregado; se vuelven a contar desde su detalle."
>
  <DataTable
    columns={[
      {
        key: 'played_at',
        label: 'Cuándo',
        render: (row) => (
          <Link to={`/partidas/${row.id}`}>{row.played_at.slice(0, 16).replace('T', ' ')}</Link>
        ),
      },
      { key: 'map', label: 'Mapa' },
      { key: 'score', label: 'Marcador', sortable: false },
    ]}
    rows={status.data?.excluded || []}
    initialSort={{ key: 'played_at', dir: 'desc' }}
    rowKey={(row) => row.id}
    empty={status.data ? 'Ninguna partida excluida.' : 'Cargando...'}
  />
</Panel>
```

`empty` distingue carga de lista vacia para no mostrar "Ninguna" un instante
cuando si hay. Sin `csvName`. `Link` y `DataTable` ya estan importados.

**`backend/tests/test_excluir_partida.py`** (lo crea la 79): clase nueva
`ExcluidasEnDatosTests`, con `override_settings(REPLAY_DIR=<tmpdir vacio>)`
como `test_api.py:277` (`import_status` lee la carpeta):

- `test_import_status_lista_las_excluidas`: A = `make_match(map_name="Bank",
  map_id=1, index=0, excluded=True)`, C = `make_match(map_name="Bank",
  map_id=2, index=1)`, B = `make_match(map_name="Club House", index=2,
  excluded=True)`. Afirma:
  - `[e["id"] for e in excluded] == [B.pk, A.pk]` (mas nueva primero; C no esta);
  - las claves de cada fila son exactamente `{"id", "played_at", "map", "score"}`;
  - el `map` de A es igual al `map` de A en `/api/matches/` y contiene
    `"(id 1)"` (C comparte nombre y slug: es la etiqueta de version);
  - el `score` de A es `"4-2"` y su `played_at` es `A.played_at.isoformat()`.
- `test_import_status_sin_excluidas_da_lista_vacia`: con una partida que cuenta,
  `excluded == []`.

**`frontend/e2e/partidas-excluidas.spec.js`** (lo crea la 79). Dentro del
mismo test, entre el paso 3 (excluir en el detalle) y el 4 (Inicio 196/28):

- 3b. `page.goto('/partidas')`; la fila
  `page.locator('tbody tr', { has: page.locator(\`a[href="/partidas/${partidaId}"]\`) })`
  contiene `excluida`, y `page.locator('tbody .chip', { hasText: /^excluida$/ })`
  tiene `toHaveCount(1)` (solo esa).
- 3c. `page.goto('/datos')`; en
  `page.locator('section.panel', { has: page.getByRole('heading', { name: 'Fuera de tus números', exact: true }) })`
  hay un link `a[href="/partidas/${partidaId}"]`; clic, la URL termina en
  `/partidas/${partidaId}` y se ve el boton "Volver a contarla".

Y despues del paso 5 (vuelta a 203/29):

- 5b. En `/datos`, ese panel muestra "Ninguna partida excluida.", y en
  `/partidas` `tbody .chip` con `/^excluida$/` tiene `toHaveCount(0)`.

`expect(errores).toEqual([])` sigue al final. El `afterEach` de la 79 ya
devuelve la partida si algo falla a mitad.

**`docs/metricas.md`**, parrafo **Partidas excluidas** (lo escribe la 79): la
frase "Sigue en la pagina Partidas (y en el CSV que baja su boton), en su
detalle y en el conteo de importadas" pasa a:

```
Sigue en la pagina Partidas, con el chip "excluida" junto a la fecha (el CSV
que baja su boton no cambia), en su detalle, en el conteo de importadas y en
Datos, que las lista en "Fuera de tus números" con enlace a cada una
```

### Tests

Backend: los dos de arriba. Vitest: ninguno (no hay logica pura nueva; el
chip es un ternario). e2e: los pasos 3b, 3c y 5b.

### Orden de implementacion

1. `views.py` y los dos tests; suite en verde.
2. `Matches.jsx` y `Datos.jsx`; `npm run build` y `npm test`.
3. Pasos del e2e y la frase de `metricas.md`; `check.sh` completo.

### Que puede romperse

- **e2e de Datos en `humo.spec.js`** (`Datos avisa...`, `Datos muestra Sin
  identificar...`): buscan por texto otros paneles; el nuevo dice "Ninguna
  partida excluida." porque `humo` corre antes que `partidas-excluidas`
  (orden alfabetico, `workers: 1`). No deberian moverse.
- **CSV de Partidas**: no cambia porque la columna no tiene `csv:`. Si el Dev
  le agrega uno, cambia; no agregarlo.
- **Etiqueta de version**: Datos muestra la misma que Partidas y el detalle
  ("Bank (id 1)"), aunque los agregados digan "Bank" (lo documenta la 79).

### Verificacion manual en el PC

Con la 79 ya probada: excluir una partida desde su detalle, ver el chip en
Partidas (y que el CSV del boton no lo trae), ver la fila en Datos → "Fuera de
tus números", seguir el enlace y "Volver a contarla": la fila desaparece de
Datos y el chip de Partidas.

Skills: no aplica (panel y tabla con `Panel`/`DataTable` existentes, e2e que ya escribe la 79).
Arena: no (una sola forma obvia: la lista va en el inventario que Datos ya lee).

OMC: plan=— · revisión=— · verificación=—

Revalidado por arquitecto 20261105T1547Z-cDskDBu contra dev 0861b0b: sigue
valido. Unico ajuste: `import_status` esta ahora en `views.py:834` (la 86,
PR #83, sumo 3 lineas en `duels`); `Matches.jsx:92` y `celdaCsv`
(`ui.jsx:85`) sin cambios. La 79 sigue sin mergear (espera al humano por
`CLAUDE.md`) y su rama mergea limpio contra dev: el orden se mantiene.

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
