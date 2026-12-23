# 145. La ultima ronda antes del cambio de lado

estado: entregado
candado: -
rama: claude/equipo-dev/145-ultima-ronda-antes-del-cambio-de-lado
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B20 (reverso de la ficha 58, primera ronda de cada mitad)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_mitades.py, frontend/src/ultimaDeMitad.js, frontend/src/ultimaDeMitad.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1646Z-r6it01, dev 20261223T1800Z-r6it09, revisor 20261223T1906Z-r6it12, qa 20261223T1928Z-r6it13, release 20261223T1928Z-r6it13

## PR

Titulo: `[equipo-dev][fullstack] Última ronda antes del cambio de lado`

### Que cambia

Tendencias suma, en «Por mitad de la partida», la tabla «Última ronda antes del cambio de lado»: por lado, cuántas
rondas cerraron la primera mitad y cuántas ganaste, contra el resto de tus rondas de ese mismo lado. Dice si tu equipo
afloja o aprieta justo antes de cambiar.

### Por que esto y no otra cosa

Ficha 145 (épica lado-y-marcador, idea B20 de `ALCANCE.md`): la ficha 58 ya medía la primera ronda de cada mitad y
faltaba la otra punta. Se compara contra el resto del mismo lado, no contra tu total, porque ataque y defensa parten de
winrates distintos.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega; sobre 7e8e05eaa, mismo código, 1567 tests backend,
  546 vitest y 180 e2e.
- Tests nuevos: `UltimaDeMitadTests` en `tests.test_mitades` (12: cambio en la R5, sin cambio de lado, ronda anterior
  que falta, prórroga, ronda sin ganador, arranque en defensa, filtros de lado y mapa, base vacía, una consulta, API),
  `ultimaDeMitad.test.js` (3) y el e2e «Tendencias muestra la última ronda antes del cambio de lado».
- QA: recuento propio igual a la API en 6 de 6 casos; bordes de la API con base sembrada y vacía, todo 200; Chromium a
  1280 y 375 px con contraste mínimo 5,71:1; tres mutaciones, todas con tests en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=0 hallazgos [revisor] · verificación=PASS [qa]. Todas en pasada propia, sin
  subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  accessibility-review, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Una consulta más en `/api/trends/` (56 ms de CPU con 1500 partidas). Esta tabla divide por
las rondas con ganador; las de mitades, prórroga por lado y primera ronda toman una ronda sin ganador como perdida, y
`metricas.md` lo dice. Match point y prórroga quedan fuera: tienen sus propias tablas.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/tendencias`, panel
«Por mitad de la partida»: la tabla nueva con 29 y 87 rondas en ataque, y 0 (con `—`) y 87 en defensa. Con el filtro de
lado en Defensa sale una nota en vez de la tabla: la demo siempre arranca en ataque.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno nuevo. La causa del scroll horizontal de Tendencias en el teléfono, que ya estaba en `dev`, quedó en la idea T13.

## Que gana quien usa la app

Tu winrate en la ronda que cierra cada mitad (la ultima antes de cambiar de
lado, sin prorroga) contra el resto de tus rondas de ese lado: si el equipo
afloja o aprieta cuando sabe que cambia. La ficha 58 ya mide la primera ronda
de cada mitad; esta mira la otra punta.

## Criterios de aceptacion

- [x] Un agregado devuelve, por lado (`Attack`, `Defense`), `rounds`,
      `won` y `winrate` de las ultimas rondas de mitad y del resto de tus
      rondas de ese lado. La ultima de la mitad es la anterior a la primera
      tras el cambio (la regla de la ficha 58, `_primera_tras_el_cambio`),
      nunca una de prorroga. Test con una partida de 8 rondas con cambio en
      la R5: la R4 es la ultima de la mitad.
- [x] Una partida que termino antes del cambio no tiene ultima de mitad: sus
      rondas van al resto. Test.
- [x] Rondas sin ganador no entran al winrate (como el resto de las tablas
      de ronda). Test.
- [x] Los filtros globales aplican sobre tu fila. Test de mapa.
- [x] Se ve en Tendencias junto a la tabla de la primera ronda de cada mitad,
      con su `n` y aviso de muestra chica; e2e con `seed_demo` y la consola
      limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- La ronda de match point (ficha 43).
- Prorroga: el cambio de lado en prorroga es otra regla (ficha 115).

## Diseno e Implementacion

(arquitecto 20261223T1646Z-r6it01; dev 20261223T1800Z-r6it09) `by_half_closer` debajo de `by_half_opener`, en `/api/trends/`, y
la tabla en «Por mitad de la partida». La ultima es la ronda `cambio - 1`; si falta su `.rec`, esa partida no tiene
ultima. Hay a lo mas una por partida: la segunda mitad no termina en un cambio de lado. El winrate va sobre las rondas
con ganador (criterio 3); las tablas de mitades vecinas no se tocaron y `metricas.md` dice la diferencia. El universo
comun de las tres tablas quedo en `_rondas_con_lado_inicial`. Desvio: la nota sin filas habla de ultimas rondas y no de
partidas que cambiaron de lado, que con el filtro en Defensa seria falso. El detalle, en `git log` de esta ficha.

## Revision 2026-12-23 sobre 61ef8eaf

(revisor 20261223T1906Z-r6it12) Aprobar, sin hallazgos. Recuento propio igual en 300 de 300 casos al azar; cuatro
mutaciones con tests en rojo; `by_half` y `by_half_opener` quedan con la misma consulta.

## QA 2026-12-23 sobre 7e8e05ea

(qa 20261223T1928Z-r6it13) **Veredicto: aprobado.** Los cinco criterios pasan.

`verificar.sh`: VERDE 7e8e05eaa (1567 tests backend, 546 vitest, 180 e2e); ese commit es 80767805 mas el candado.

- **Criterio 1, 2, 3 y 4 (regla, sin cambio, sin ganador, filtros):** base sembrada con 13 partidas de `factories.py`
  (arranque en cada lado, prorroga, R3 que falta, R3 sin ganador, sin cambio de lado, una sola ronda, cambio en la R2,
  excluida, R3 sin tu fila, sin lado inicial) y `runserver`. Un recuento partida por partida contra `GET /api/trends/`
  da lo mismo en 6 de 6 (sin filtro, cada lado, dos mapas, Quick Match). A mano: ultima en ataque = R3 perdida, R3
  ganada, R3 sin ganador y R1 ganada: 4 rondas, 3 con ganador, 2 ganadas, 66.7; en defensa, dos ganadas y una perdida: 3, 3,
  2, 66.7. La API da eso.
- **Criterio 5 (Tendencias):** e2e en verde. En Chromium, 1280 y 375 px, sin filtro, `?side=Defense` y `?map=oregon`:
  tabla, aviso de muestra chica y consola limpia. Con un filtro sin rondas la pagina muestra su estado vacio.
- **Bordes:** `until=foo`, `side=xx`, `side=attack`, `map=%00`, `days=abc`, `days=99999999999`, `session=abc`,
  filtros vacios y `side` repetido, con base sembrada y con base vacia: todo 200, filas en cero con `winrate` nulo.
  Vecinos (`overview`, `coach`, `operators`, `duels`, `sessions`, `rounds/lost-alive`, `matches/?page=-1`): 200.
- **Mutaciones** (en una copia, `tests.test_mitades`): todas las anteriores al cambio en vez de solo la ultima, 8 tests
  en rojo; dividir por `rounds`, 1; dejar entrar la prorroga en `_rondas_con_lado_inicial`, 4 (de las tres tablas).
- **Costo:** con 1500 partidas y 13500 rondas, `by_half_closer` hace 1 consulta de 56 ms de CPU (`by_half_opener`, 4 y
  180 ms); el plan busca las subconsultas por el indice unico de partida y numero.
- **Build:** chunk inicial 204.5 -> 204.6 kB; `Trends` 40.2 -> 41.4 kB (+2.8 %).

Sin migracion, `recompute` ni parser: nada que verificar en el PC.

Skills: django-patterns (de turno, skillsf99): consultas constantes, plan e indices de la consulta nueva.
Skills del repo: accessibility-review (0 Critical, 0 Major en lo agregado: contraste minimo 5.71, foco visible de 2 px, CSV y tabla alcanzables con Tab, nombre en la region; el scroll horizontal de Tendencias a 375 px es igual en dev, idea T13), validate-data (dos valores a mano, denominador = rondas con ganador, sin promedio de promedios, `n` a la vista), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente)

## Para el humano

(nada)
