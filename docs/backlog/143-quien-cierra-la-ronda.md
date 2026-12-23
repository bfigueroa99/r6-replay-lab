# 143. Quien cierra la ronda

estado: entregado
candado: -
rama: claude/equipo-dev/143-quien-cierra-la-ronda
tipo: funcionalidad
epica: impacto
area: fullstack
prioridad: 3
fuente: ALCANCE.md K7
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_quien_cierra.py, frontend/src/cierreDeRonda.js, frontend/src/cierreDeRonda.test.js, frontend/src/components/CierreDeRonda.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/humo.spec.js, docs/metricas.md, backend/tests/test_excluir_partida.py
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261118T1211Z-cMNRUxv, arquitecto 20261221T2112Z-crmpqE6 (revalida), dev 20261222T2029Z-vpl079i, revisor 20261223T1652Z-r6it02, qa 20261223T1706Z-r6it04, release 20261223T1706Z-r6it04

## PR

Titulo: `[equipo-dev][backend] Quién cierra la ronda en Duelos`

### Que cambia

En Duelos, un panel nuevo «Quién cierra la ronda» dice, en las rondas que terminan por eliminación, cuántas veces
la última baja fue tuya cuando ganan y cuántas fuiste el último de tu equipo en caer cuando pierden, por lado y en
total. Separa al que remata del que abre, que es lo único que medía Duelos de apertura.

### Por que esto y no otra cosa

Ficha 143 (épica impacto, idea K7 de `ALCANCE.md`). Se lee del feed al consultar, como Estado al matar, sin columna
nueva. Se descartó contar las rondas sin dato como «no la cerraste»: van aparte y se informan.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega, 1513 tests backend, 525 vitest, 168 e2e.
- Tests nuevos: `tests.test_quien_cierra` (15: cierre tuyo y de un compañero, caer último, objetivo o tiempo,
  teamkill, muerte sin autor, abandono, intercambio final, suicidio, sin feed, lado, consultas constantes, API),
  `cierreDeRonda.test.js` (7) y el e2e «Duelos muestra quién cierra la ronda».
- QA: recuento propio igual en 34 combinaciones de filtros y bases; bordes de la API; Chromium a 1280, 390 y 320 px;
  contraste mínimo 5,71:1; mutación.
- OMC: plan=— [arquitecto] · revisión=sin hallazgos [dev] · revisión=3 hallazgos (0 arreglados) [revisor] ·
  verificación=PASS [qa]. Todas en pasada propia, sin subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, accessibility-review,
  design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Quedan tres hallazgos que no bloquean: la nota de las rondas que no entran no nombra
la baja del equipo que ya había perdido (MEDIUM, texto); un abandono de quien ya cayó saca la ronda de la cuenta
(LOW, solo antes de Y9S1); el CSV baja el % sin las rondas (LOW). Partirlo por operador queda fuera.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/duelos`: panel
«Quién cierra la ronda» con Ataque 49 de 49, Defensa 52 de 52 y 101 rondas que no entran.

### Verificar en el PC

En Duelos, con la base real: Ganadas + Perdidas del Total + las rondas de la nota «no entran» = rondas por
eliminación de «Cómo se cierran tus rondas» (Tendencias) con los mismos filtros.

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Los tres hallazgos de arriba, anotados en `ALCANCE.md`.

## Que gana quien usa la app

En las rondas que se cierran por eliminacion, cuantas veces la ultima baja
fue tuya cuando ganan, y cuantas fuiste la ultima victima de tu equipo
cuando pierden, por lado: separa al que remata del que abre, que es lo
unico que hoy mide Duelos de apertura.

## Criterios de aceptacion

- [x] Agregado nuevo sobre tus rondas filtradas con
      `Round.win_condition == "KilledOpponents"`: en las ganadas, la ultima
      baja del feed (`Kill` de mayor `order`, sin teamkills) y si su autor
      eres tu (`closed`); en las perdidas, si la victima de esa ultima baja
      eres tu (`last_to_fall`). `rounds`, conteo y `pct` por lado y total.
      Test con una ronda ganada que cierras, una que cierra un compañero y
      una perdida en que caes ultimo.
- [x] Las rondas ganadas por objetivo o tiempo (o con `win_condition`
      vacio) no entran. Test.
- [x] Una ultima baja que es teamkill o muerte sin autor deja la ronda
      fuera del conteo de cierre, no la cuenta como tuya ni ajena. Test.
- [x] Los filtros globales aplican sobre tu fila; test con filtro de lado.
- [x] Se ve en Duelos o en el Resumen (el arquitecto elige) como tabla chica
      por lado con el `n` de rondas a la vista y aviso si es chico; sin dato,
      una nota. e2e con `seed_demo` y consola limpia. Fila nueva en
      `docs/metricas.md`.

## Fuera de alcance

- Partirlo por operador (otro tramo).
- Usarlo en el Rating.

## Diseno, implementacion, revision y QA

La regla vive en `docs/metricas.md` (**Quién cierra la ronda**); el detalle de cada etapa, en `git log` de esta
ficha. Revision sobre 1e9087ae: aprobar, 1 MEDIUM y 2 LOW sin arreglar (estan en Riesgos). QA sobre ee3e878a: los
cinco criterios con evidencia.

## Para el humano

- Hallazgos de la revision que no bloquean: la nota de «no entran» no nombra el intercambio final (MEDIUM, texto) y un abandono de quien ya cayo saca la ronda de la cuenta (LOW, solo antes de Y9S1); el CSV del panel baja el % sin las rondas (LOW).
