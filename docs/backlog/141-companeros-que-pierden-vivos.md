# 141. Compañeros que pierden vivos

estado: entregado
candado: -
rama: claude/equipo-dev/141-companeros-que-pierden-vivos
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C20 (el reverso de la 131, `won_without_me`, que ya cuenta quien seguia vivo en las rondas que el equipo gano sin ti)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_vivo_en_perdidas.py, frontend/src/vivoEnPerdidas.js, frontend/src/vivoEnPerdidas.test.js, frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261114T0316Z-cwWsU9i, arquitecto 20261221T2112Z-crmpqE6 (revalida), dev 20261223T1652Z-r6it03, revisor 20261223T1706Z-r6it04, qa 20261223T1717Z-r6it05, dev 20261223T1748Z-r6it08, revisor 20261223T1800Z-r6it09, qa 20261223T1803Z-r6it10, release 20261223T1803Z-r6it10

## PR

Titulo: `[equipo-dev][backend] Quién sigue vivo en las rondas perdidas`

### Que cambia

En Compañeros, el panel nuevo «Quién sigue vivo en las perdidas» dice, por compañero habitual, en cuántas de las rondas que
tu equipo perdió con él terminó vivo, y en cuántas de esas mismas terminaste vivo tú. Hasta ahora solo se veía quién seguía
vivo en las que ganaste sin ti.

### Por que esto y no otra cosa

Ficha 141 (épica escuadra, idea C20 de `ALCANCE.md`), el reverso de la 131. Se calcula al consultar con columnas que ya
existen. La comparación es en las mismas rondas y no contra tu promedio general, que mezclaría partidas sin ese compañero.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega.
- Tests nuevos: `tests.test_vivo_en_perdidas` (14: conteo, sin ganador, tasa pareada, tasa total, rival, no habitual, cinco
  partidas justas, lado, orden, muestra chica, sin pérdidas, consultas constantes, API y quien se fue de la partida),
  `vivoEnPerdidas.test.js` (5) y el e2e «Compañeros muestra quién sigue vivo en las perdidas».
- QA: recuento propio igual a la API en 17 de 17 casos sobre tres bases; bordes de la API; Chromium a 1280, 640 y 375 px;
  contraste mínimo 5,71:1; mutación.
- OMC: revisión=0 hallazgos [dev] · revisión=0 hallazgos [revisor, dos pasadas] · verificación=FAIL y, tras el arreglo, PASS
  [qa]. Todas en pasada propia, sin subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy, sql-queries,
  accessibility-review, design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Quien se fue de la partida sin caer figura vivo: desde Y9S1 el `.rec` no trae el abandono, y lo
dicen la ayuda del panel y `docs/metricas.md`. Seguir vivo no dice si se guardó o si peleó. Marcar esas rondas en el detalle
de la partida queda fuera.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/companeros`: debajo de
«Rondas que tu equipo ganó sin ti», la nota «Terminaste vivo en 12 de tus 87 rondas perdidas (14%).» y tres filas: Chamo y
Seba con 29 de 87, Nico con 14 de 42. Con «Solo ataque», «Sin rondas perdidas con estos filtros.».

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Idea C22 en `ALCANCE.md` (la diferencia contigo a la vista, también en el teléfono) y ficha 162 (la misma frase sobre quien
se fue, en otra fila de `metricas.md`).

## Que gana quien usa la app

En Compañeros, por compañero habitual, cuantas de las rondas que tu equipo
perdio jugando con el terminaron con el vivo: quien se guarda cuando la ronda
se va. Hoy la app cuenta quien sigue vivo en las que ganaste sin ti (131),
pero no en las perdidas.

## Criterios de aceptacion

- [x] Agregado nuevo: por compañero habitual (el mismo criterio de
      habitual que `won_without_me`), sobre tus rondas filtradas que tu
      equipo perdio (`Round.my_team_won=False`; sin ganador no cuenta) y en
      que el estaba en tu equipo: `lost_rounds`, `alive_at_end` (su
      `RoundPlayer.survived`) y `pct`. Test con un compañero vivo en 2 de 3
      perdidas y una ronda ganada que no entra.
- [x] Al lado, la misma tasa tuya en esas rondas (tu `survived`), para
      comparar. Test.
- [x] Un jugador que en otra ronda fue rival no suma en esa ronda (se lee
      `team_index` ronda por ronda). Test.
- [x] Los filtros globales aplican sobre tu fila de la ronda; test con
      filtro de lado.
- [x] Panel o columna en Compañeros, junto a "Ganadas sin ti", con el `n`
      (perdidas juntos) a la vista y aviso de muestra chica; sin filas, una
      nota. e2e con `seed_demo`, numeros de la API y consola limpia. Fila
      nueva en `docs/metricas.md`.

## Fuera de alcance

- Marcar esas rondas en el detalle de partida (otro tramo, como F27).
- Distinguir "vivo y escondido" de "vivo peleando": el `.rec` no trae
  posicion ni dano.

## Diseno e Implementacion

(arquitecto 20261114T0316Z-cwWsU9i; dev 20261223T1652Z-r6it03 y 20261223T1748Z-r6it08) `alive_in_losses` despues de
`won_without_me` (dos consultas, constantes), clave nueva en `/api/teammates/`, `vivoEnPerdidas.js` y el panel. Corte de 10
rondas y no 5: se comparan dos % sobre el mismo `n`. El detalle, en `git log` de esta ficha.

Hallazgo corregido (QA 20261223T1717Z-r6it05, MEDIUM): `metricas.md` decia que quien se fue (`PLAYER_LEAVE`) figura no
vivo, y es al reves. Se corrigio la fila y la ayuda del panel, con un test que lo fija. Ningun numero cambio.

## Revision 2026-12-23 sobre 547a6e94

(revisor 20261223T1706Z-r6it04 y, tras el arreglo, 20261223T1800Z-r6it09) Aprobar, sin hallazgos en las dos pasadas.

## QA 2026-12-23 sobre 23269db9

(qa 20261223T1803Z-r6it10) **Veredicto: aprobado.** El hallazgo 1 de la QA anterior esta cerrado.

`verificar.sh`: VERDE 23269db9d (1543 tests backend, 533 vitest, 170 e2e), con `origin/dev` aa188215 dentro.

Bases propias en el scratchpad: vacia, `seed_demo` y `seed_demo` revuelta (supervivencia al azar, 20 rondas sin
ganador, 126 perdidas de los dos lados, Seba pasado a rival en parte de las rondas, una partida excluida). `runserver` en el 8102.

- [x] **Agregado:** recuento propio en Python, ronda por ronda y sin la consulta, contra `curl /api/teammates/`: 3 de 3
      casos iguales en la vacia, 7 de 7 en el seed y 7 de 7 en la revuelta (sin filtro, por lado y por operador).
      Seed: Chamo y Seba 29 de 87 = 33.3 %, Nico 14 de 42. Revuelta: Chamo 50 de 121 = 41.3 %, Seba 33 de 98 = 33.7 %.
- [x] **Tu tasa, pareada:** revuelta, 36 de 121 = 29.8 % en total, y 29 de 98 = 29.6 % en las de Seba.
- [x] **Rival:** el recuento salta las rondas de Seba en el otro equipo; coincide (98 y no 121).
- [x] **Filtros:** revuelta, Ataque 48 + Defensa 73 = 121. Con `until=foo`, `days=-1`, `days=99999999999`, `side=xx`,
      `map=noexiste`, filtros vacios, `min_rounds=abc` y `operator=%00`: 200, sin traceback; vecinos igual.
- [x] **Panel y `metricas.md`:** Chromium a 1280, 640 y 375 px con `?operator=Ash` de la revuelta: numeros de la API, `*`
      solo en Nico (8 rondas), CSV con los mismos valores, sin desborde de la pagina y consola limpia. La fila de
      `metricas.md` ya dice que quien se fue figura vivo, y lo fija `test_quien_se_fue_sin_caer_figura_vivo`.

**Mutacion** (codigo restaurado despues): tu supervivencia sin parear, 1 test en rojo; contar las rondas sin ganador, 1.
Exigir mas de 5 partidas en vez de 5 **no hacia caer nada**: se agrego `test_con_cinco_partidas_justas_ya_es_habitual`,
que pasa hoy y cae con esa mutacion.

**Accesibilidad:** 0 Critical, 0 Major. Tab recorre CSV, cinco encabezados y tres enlaces, con contorno de 2 px y 24 px de
alto o mas; ordenar con Enter cambia `aria-sort`. Contraste: textos 5.71:1, celdas, enlaces y `*` 14.17:1.

**Datos:** conteos sumados, `n` a la vista, `None` sin perdidas. Chunk inicial 204.01 kB (203.89 antes). Sin migracion,
parser, Electron ni `.ps1`: nada que verificar en el PC.

Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (sin ideas nuevas: a 375 px los dos % quedan tras el scroll, ya es C22), validate-data (29/87, 50/121, 33/98 y 36/121 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (receta 3, pasada propia: 5 de 5 VERIFIED)

## Para el humano

(nada)
