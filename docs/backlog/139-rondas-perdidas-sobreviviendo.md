# 139. Rondas perdidas sobreviviendo

estado: entregado
candado: -
rama: claude/equipo-dev/139-rondas-perdidas-sobreviviendo
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F11
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_perdidas_vivo.py, frontend/src/perdidasVivo.js, frontend/src/perdidasVivo.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261113T2318Z-chc2kiA, arquitecto 20261114T0040Z-c3LsMAo, dev 20261118T1211Z-cMNRUxv, revisor 20261207T1839Z-sf5dbine, dev 20261214T2331Z-cbFs9gF, revisor 20261221T2020Z-crmpqE6, qa 20261222T0031Z-c9P6Dh3, release 20261222T0031Z-c9P6Dh3
## PR

Titulo: [equipo-dev][fullstack] Rondas perdidas sobreviviendo

### Que cambia

Tendencias suma el panel "Rondas perdidas sobreviviendo": cuantas rondas
terminaste vivo y tu equipo igual perdio, sobre tus rondas perdidas, por lado,
total y por mapa (con version), y las 10 mas recientes con enlace que abre esa
ronda en el detalle. Endpoint nuevo `GET /api/rounds/lost-alive/` con los
filtros globales.

### Por que esto y no otra cosa

Ficha 139 (`ALCANCE.md` F11, epica revision-de-rondas). Proporcion sobre las
perdidas y no sobre todas las rondas: si no, perder mas bajaria el numero.
Endpoint propio y no dentro de `/api/trends/`, que ya es grande. No juzga si
quedarse vivo estuvo bien: el `.rec` no trae plants exactos ni posiciones.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE en el ultimo commit de la rama (ver el
  comentario del Release), 1454 tests backend, 472 vitest, 125 e2e.
- Tests nuevos: `backend/tests/test_perdidas_vivo.py` (13: perdidas vivo sobre
  perdidas con ganadas y sin ganador fuera, por lado, ronda sin lado, por mapa
  con version y desempate, filtros de lado y mapa, recientes con orden y tope
  de 10, sin rondas, solo ganadas, companero vivo no cuenta, 3 consultas fijas,
  API con `until=foo`/`page=-1`); `frontend/src/perdidasVivo.test.js` (4); e2e
  "Tendencias muestra las rondas perdidas sobreviviendo"; `lost-alive` en
  `test_excluir_partida.py`.
- QA: API en base vacia y sembrada, 5 valores recalculados a mano iguales;
  Playwright: teclado, foco visible, contraste 5.71:1, consola limpia;
  mutaciones de orden, tope y conteo por lado caen.
- OMC (Diseno): plan=— · revisión=— · verificación=—
- OMC (Implementacion): plan=— · revisión=no disponible (sin subagentes) · verificación=—
- OMC (Revision): plan=— · revisión=4 LOW (0 arreglados, confirmados) · verificación=—
- OMC (QA): plan=— · revisión=— · verificación=PASS
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development,
  ux-copy, modern-web-guidance, omc, verification-before-completion,
  accessibility-review, validate-data.

### Riesgos y lo que no entra

Sin migracion, `recompute`, parser ni instalador: se calcula al consultar sobre
`survived` y `my_team_won`. Fuera: senales del Coach, lo mismo para companeros
(C20), marcar esas rondas en el detalle (F27). Quedan 4 LOW de la revision
(frase de la ayuda en clave de Bomba, un comentario viejo, la fecha sin hora en
"Las más recientes", el e2e que solo cuenta filas por mapa).

### Como probarlo en 2 minutos

```
cd backend; python manage.py seed_demo; python manage.py runserver
```
Abrir `http://127.0.0.1:8000/tendencias`: el panel debajo de "Rondas cortas y
largas" con Defensa 87 / 12 / 14 %; clic en el primer "Ronda N" de "Las más
recientes" abre la partida en esa ronda.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Cuantas rondas terminaste vivo y tu equipo igual las perdio, por lado y por
mapa, con la lista de las mas recientes para abrirlas.

## Criterios de aceptacion

- [x] `lost_alive(**filters)` por lado y total sobre las perdidas; ganadas y sin ganador fuera.
- [x] Por mapa con version y filtros globales.
- [x] Las 10 perdidas vivo mas recientes con enlace a la ronda (`#ronda-N`, la convencion de la app).
- [x] Panel en Tendencias con ayuda; e2e sobre `seed_demo` contra la API, consola limpia.
- [x] Fila en `docs/metricas.md` y su corte en `## Muestra minima`.

## Diseno, Implementacion y Revision (condensado)

Arquitecto 20261114T0040Z-c3LsMAo: endpoint propio, tres consultas fijas,
`MUESTRA_CORTE` reusado. Dev 20261118T1211Z-cMNRUxv: diseno completo, TDD con
rojo visto; dev 20261214T2331Z-cbFs9gF: corrigio el HIGH de la revision del
2026-12-07 (`lost-alive` sin clasificar en `test_excluir_partida.py`).
Revision 20261221T2020Z-crmpqE6 sobre c9e37d8: aprobar, 4 LOW sin arreglar
(arriba). El detalle de cada etapa queda en `git log` de esta rama.

## QA 2026-12-22 sobre eb5ad41

(qa 20261222T0031Z-c9P6Dh3) `verificar.sh` VERDE eb5ad41fe (1454/472/125).
API en base vacia (7 combinaciones de filtros borde: 200, ceros, `pct` null) y
en base sembrada con `factories.py` (total 6/4 66.7, ataque 3/2, defensa 2/1,
Bank 4/3, Club House 2/1, recientes en orden: igual que a mano). Playwright:
3 tablas, Tab al enlace, foco visible, Enter abre `/partidas/2#ronda-3`,
contraste 5.71:1, consola limpia. Chunk inicial +0,02 %. Mutaciones de orden,
tope y conteo por lado: caen sus tests. `omc-verifier`: PASS, 5 VERIFIED.
Veredicto: `aprobado`. El detalle completo, en el commit c6583b5.

Skills del repo: accessibility-review, validate-data, verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
