# 140. Ventaja tirada marcada en el detalle de partida

estado: entregado
candado: -
rama: claude/equipo-dev/140-ventaja-tirada-marcada-en-el-detalle
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F26 (salio del Fuera de alcance y de la lista de la 133, ya en dev)
archivos: backend/replays/views.py (match_detail), backend/tests/test_ventaja_tirada_en_detalle.py (nuevo), frontend/src/ventajaTiradaDetalle.js (nuevo), frontend/src/ventajaTiradaDetalle.test.js (nuevo), frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261113T2318Z-cpCpgff, arquitecto 20261114T0104Z-choi73m, dev 20261221T2112Z-crmpqE6, revisor 20261222T0123Z-ciYoKui, qa 20261222T0210Z-c94dc9R, release 20261222T0210Z-c94dc9R

## PR

Titulo: `[equipo-dev][frontend] Ventaja tirada marcada en el detalle de partida`

### Que cambia

En el detalle de partida, la pestaña de cada ronda que tu equipo perdio despues de quedar con mas
vivos lleva una raya y un `+N` visible, y su `title` dice "ventaja tirada: +N". Ves en la propia
partida que rondas se tiraron, sin ir a Duelos.

### Por que esto y no otra cosa

Ficha 140, de `ALCANCE.md` F26 (quedo fuera de la 133, que da el total en Duelos). Una sola regla:
el detalle llama a `metrics.ventaja_maxima` con el mismo feed que `thrown_advantage`; reimplementarla
o guardarla en una columna nueva se descarto.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (ver QA; 1463 tests backend,
  478 vitest, 126 e2e en la QA).
- Tests nuevos: `tests.test_ventaja_tirada_en_detalle` (5v4 = 1, 5v3 = 2, eliminacion ganada = 0,
  sin bajas y sin tu fila = null, coincide con Duelos, consultas constantes con 1 y 3 rondas);
  `ventajaTiradaDetalle.test.js` (6 casos); e2e "el detalle marca las rondas con ventaja tirada".
- QA: las 29 partidas del seed contra Duelos (64 con ventaja, 25 tiradas, `recent` contenido),
  dos valores a mano (2 y 1), bordes de la API, contraste 11.44:1, teclado, mutacion.
- OMC: revisión=2 MEDIUM y 4 LOW (4 arreglados) [dev] · revisión=5 LOW (0 arreglados) [revisor] ·
  verificación=PASS [qa]
- Skills del repo: test-driven-development, testing-strategy, accessibility-review, validate-data,
  verification-before-completion.

### Riesgos y lo que no entra

Sin migracion ni `recompute`: `max_advantage` se calcula al consultar, como Duelos, sin consultas
extra. Fuera: rondas dadas vuelta en inferioridad (F12), linea de vivos (F13), filtro de tiradas.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir
`http://127.0.0.1:8000/partidas/29#ronda-6`: la pestaña R6 lleva la raya y `+1`; R3 (ganada con
ventaja 2) no.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

En el detalle de partida, las pestañas de las rondas que tu equipo perdio
despues de quedar con mas vivos llevan una marca, con la ventaja maxima en el
`title`: ves en la propia partida cuales se tiraron sin ir a Duelos. Duelos
(ficha 133) da el total entre partidas; esto lo pone donde se revisa la ronda.

## Criterios de aceptacion

- [x] `/api/matches/<id>/` suma a cada ronda `max_advantage`: el valor de
      `metrics.ventaja_maxima` sobre el feed de esa ronda (`Kill`, `Death`,
      `PlayerLeave` en orden, con `clock`) para tu equipo, o `null` si no
      hubo ventaja medible. Misma regla que `/api/duels/thrown-advantage/`, sin
      reimplementarla: test que para una partida sembrada compara cada ronda
      con lo que cuenta `thrown_advantage` filtrado a esa partida.
- [x] Test de la vista: ronda 5v4 perdida -> `max_advantage: 1`; ronda que
      llego a 5v3 y se perdio -> `2`; eliminacion ganada sin ventaja previa ->
      `null` o `< 1`; ronda sin bajas -> `null`. Sin consultas extra por
      ronda (`assertNumQueries` constante con 1 y con 3 rondas).
- [x] Funcion pura en el frontend `esVentajaTirada(ronda)`:
      `my_team_won === false` y `max_advantage >= 1`; vitest con ganada con
      ventaja, perdida con ventaja, perdida sin ventaja y sin ganador.
- [x] La pestaña de una ronda tirada lleva una marca visible (clase y texto
      corto, no solo color) y su `title` suma "Ventaja tirada: +N"; las
      demas pestañas se ven igual que hoy. e2e sobre `seed_demo`: la primera
      ronda tirada que da la API tiene la marca y una ronda ganada no;
      consola limpia.
- [x] Fila en `docs/metricas.md` (o la de Ventaja numérica tirada ampliada)
      que diga que el detalle usa la misma regla.

## Fuera de alcance

- Marcar las rondas dadas vuelta en inferioridad (F12).
- La linea de vivos de la ronda (F13).
- Un filtro de "solo rondas tiradas" en la tira de rondas.

## Diseno

(arquitecto 20261114T0104Z-choi73m) `match_detail` suma `max_advantage` por ronda con
`metrics.ventaja_maxima` sobre lo prefetcheado (mismo feed y `team_of` que `thrown_advantage`;
`null` sin tu fila); `esVentajaTirada` en el frontend aplica `>= 1` a las perdidas; la pestaña lleva
clase `tirada`, `+N` visible y texto para lector, sin `aria-label`. Detalle completo en `git log`.

## Implementacion

(dev 20261221T2112Z-crmpqE6) El diseno completo, con TDD (rojo visto en Django y vitest). Desvios:
`title` en minuscula como el resto, y el nombre accesible "+N de ventaja tirada" por label-in-name.
Revision ciega del Dev: 2 MEDIUM y 4 LOW, 4 arreglados (label-in-name, contraste del `+N` en la
activa, mayuscula del `title`, test de eliminacion).
OMC: plan=— · revisión=2 MEDIUM y 4 LOW (4 arreglados) · verificación=—

## Revision 2026-12-22 sobre 233e437

(revisor 20261222T0123Z-ciYoKui) Aprobar, 5 LOW sin corregir y que no bloquean: rama del e2e sin
tiradas no prueba la marca; el test de coincidencia no compara las ganadas con ventaja; `title` en
minuscula; calculo al consultar (precedente de `thrown_advantage`); "pestaña" con ñ en un comentario.
OMC: plan=— · revisión=5 LOW (0 arreglados) · verificación=—

## QA 2026-12-22 sobre 7471cd1

(qa 20261222T0210Z-c94dc9R; la rama al dia con `origin/dev`, 0 commits atras)

Veredicto: todos los criterios con evidencia -> `aprobado`.

- Puerta: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s -- --de-nuevo`
  -> `VERDE 7471cd173 en 198s: 1463 tests backend, 478 vitest, 126 e2e` (salida 0).
- Base sembrada (`R6_ENV_FILE` y `SQLITE_PATH` en el scratchpad, `migrate`, `seed_demo`: 29
  partidas, 203 rondas; `runserver 127.0.0.1:8140`). Criterio 1, recorriendo
  `/api/matches/<id>/` de las 29: 64 rondas con `max_advantage >= 1` y ganador, 25 perdidas;
  `/api/duels/thrown-advantage/` da `rounds 64`, `thrown 25`, y los 20 de `recent`
  (`round` = `number + 1`) son todos rondas perdidas marcadas en el detalle.
- Recalculado a mano desde `Event` (`Kill` en orden, vivos por `team_index`): partida 29 R3
  -> ventaja maxima 2 (API 2, ganada: sin marca); R6 -> 1 (API 1, perdida: tirada).
- Bordes: `/api/matches/0/`, `/999999/` y `/foo/` -> 404; `/api/matches/1/?until=foo`,
  `thrown-advantage/?until=foo`, `?map=`, `/api/matches/?offset=-1`, `?limit=foo` -> 200.
- Pantalla (Playwright, script en el scratchpad, `/partidas/29#ronda-6`): la pestaña lleva
  `round-tab loss active tirada`, texto visible `R6 DEF +1 de ventaja tirada` y `title`
  `... · ventaja tirada: +1`; las demas sin `tirada`. Consola: 0 errores.
- Accesibilidad (skill `accessibility-review`): `<button>` nativo, alcanzable con Tab, nombre
  accesible con el `+1` visible (label-in-name, 2.5.3); contraste de `.marca-tirada` (10 px,
  700) 11.44:1 sobre el fondo compuesto de la pestaña activa (1.4.3). Sin Critical ni Major.
- Chunk inicial de `vite build`: 200.38 kB en dev -> 200.50 kB en la rama (+0.06 %).
- Mutacion: `>= 1` -> `> 1` en `esVentajaTirada` tumba 2 vitest; `=== false` -> `!== true`
  tumba `sin ganador no es tirada`; `views.py` con el equipo rival (`1 - mia.team_index`)
  tumba 4 tests Django, `test_el_detalle_coincide_con_duelos` entre ellos. Restaurado.
- `validate-data` sobre la fila **Ventaja numérica tirada**: la marca es por ronda (sin tasa ni
  muestra minima), la regla es la de Duelos (misma funcion), sin division.

Skills del repo: accessibility-review (teclado, nombre y contraste medido: 0 hallazgos en lo
agregado), validate-data (fila sin division ni tasa; 2 valores recalculados a mano: 2 y 1),
verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=— · verificación=PASS (omc-verifier: 5/5 VERIFIED; 1 LOW: CaptureQueriesContext en vez de assertNumQueries, equivalente)

## Para el humano

(nada)
