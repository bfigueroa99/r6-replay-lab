# 146. Que mapas te tocan semana a semana

estado: entregado
candado: -
rama: claude/equipo-dev/146-que-mapas-te-tocan
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 3
fuente: ALCANCE.md E11
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_mapas_por_semana.py, backend/tests/test_excluir_partida.py, frontend/src/mapasPorSemana.js, frontend/src/mapasPorSemana.test.js, frontend/src/components/MapasPorSemana.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1732Z-r6it06, dev 20261223T1814Z-r6it11, revisor 20261223T1929Z-r6it14, dev 20261223T1928Z-r6it13, revisor 20261223T2005Z-r6it16, qa 20261223T2018Z-r6it17, release 20261223T2018Z-r6it17

## PR

Titulo: `[equipo-dev][fullstack] Qué mapas te tocan: tus partidas por mapa, semana a semana`

### Que cambia

Tendencias suma el panel «Qué mapas te tocan»: cuántas partidas jugaste en cada mapa en cada una de tus últimas 8 semanas con
partidas, y al lado tu winrate de partida en ese mapa. Se ve qué mapa te sale cada vez más, cuál dejó de salir y si tus
números de uno son de hace un mes.

### Por que esto y no otra cosa

Ficha 146 (épica progreso, idea E11 de `ALCANCE.md`): ninguna pantalla mostraba la frecuencia de un mapa en el tiempo. Tabla y
no barras apiladas: serían hasta 20 colores imposibles de distinguir, con celdas de 0 a 3 partidas. Sin flecha de tendencia:
con tan pocas partidas por semana, una subida es azar del sorteo.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega; sobre 1d5b52559, mismo código, 1596 tests backend, 563
  vitest y 182 e2e.
- Tests nuevos: `tests.test_mapas_por_semana` (16: mapa por semana, borde domingo y lunes, ventana de 8 semanas con huecos,
  desde tu última partida, sin resultado, versiones de un mapa, filtros, excluidas, tres consultas, API),
  `mapasPorSemana.test.js` (10) y el e2e «Tendencias muestra qué mapas te tocan por semana».
- QA: recuento propio igual a la API con cuatro combinaciones de filtros; 19 consultas borde con base sembrada y vacía, todo
  200; Chromium de 1280 a 320 px, contraste mínimo 5,71:1 y orden con el teclado; tres mutaciones, todas con tests en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=1 hallazgo, corregido, y 0 en la segunda pasada [revisor] · verificación=PASS
  [qa]. Todas en pasada propia, sin subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  accessibility-review, design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Tendencias hace una llamada más, de tres consultas fijas. No entra comparar con el pool oficial de
la temporada (dato de Ubisoft) ni el winrate por semana de cada mapa (muestra demasiado chica).

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/tendencias`, panel «Qué
mapas te tocan»: columnas 27-07 y 03-08; Bank con 0 y 10 partidas, Club House con 10 y 0, Border con 0 y 9 y su winrate con
`*` (menos de 10 con resultado).

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

En Tendencias, cuantas partidas jugaste en cada mapa por semana en las
ultimas 8 semanas, con tu winrate de partida al lado: ver como rota el pool,
que mapa te sale cada vez mas y si tus numeros de un mapa son de hace un mes.
Ninguna pantalla muestra hoy la frecuencia de un mapa en el tiempo.

## Criterios de aceptacion

- [x] Un agregado devuelve las ultimas 8 semanas ISO con partidas (desde la
      ultima partida filtrada hacia atras, no desde hoy) y, por mapa (por
      version, como Mapas), `matches` por semana y `matches`, `wins` y
      `winrate` de partida en esas 8 semanas. Test con partidas en tres
      semanas y dos mapas.
- [x] Las partidas sin resultado cuentan en `matches` y no en el winrate
      (como `match_result`). Test.
- [x] Los filtros globales aplican (tipo, modo, fechas, sesion; lado,
      operador y sitio se ignoran como en `match_queryset`). Test de tipo.
- [x] Panel en Tendencias: tabla mapa x semana con el conteo por celda (o
      grafico de barras apiladas, lo decide el diseno con `dataviz`) y el
      winrate al lado; sin partidas, un texto y no un error; e2e con
      `seed_demo` y la consola limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Comparar contra el pool oficial de la temporada (dato de Ubisoft).
- Winrate por semana de cada mapa (muestra demasiado chica por celda).

## Diseno

(arquitecto 20261223T1732Z-r6it06; el detalle, en `git log`) Semana ISO segun la hora guardada; las 8 mas recientes con
partidas, desde la ultima filtrada. Endpoint propio, `match_queryset` sin las excluidas, tres consultas fijas. Tabla y no
barras; el winrate con menos de 10 partidas con resultado lleva `*` y no se oculta.

## Implementacion

(dev 20261223T1814Z-r6it11) `maps_by_week`, `/api/maps/weekly/`, `mapasPorSemana.js`, `MapasPorSemana.jsx` en Tendencias y dos
filas de `metricas.md`. Desvio: sin el `order_by()` vacio del diseno (desde Django 3.1 el orden del modelo no entra en el
`GROUP BY`). (dev 20261223T1928Z-r6it13) Corrige los textos del hallazgo de la revision, con su e2e.

## Revision

(revisor 20261223T1929Z-r6it14, sobre 5513c15cd) Corregir, un MEDIUM: con un filtro de mapa la nota decia «semanas en que no
jugaste» y no era cierto. Agrego el test del lunes a las 00:00.
(revisor 20261223T2005Z-r6it16, sobre 1c8c8b66) Veredicto: aprobar, sin hallazgos. Recuento propio igual a la API con nueve
combinaciones de filtros.

## QA

### QA 2026-12-23 sobre 1d5b5255

(qa 20261223T2018Z-r6it17; pasada propia, sin subagente)

`verificar.sh`: VERDE 1d5b52559 (1596 tests backend, 563 vitest, 182 e2e), con `origin/dev` d2b5174e dentro.

**Bases:** una vacia y otra con `seed_demo` mas 77 partidas de `tests/factories.py` en 10 semanas con tres huecos (excluidas,
sin resultado, sin rondas, de una ronda, dos versiones de Consulate, dos tipos), con `runserver`.

- **8 semanas, por version:** recuento propio con `sqlite3` y fechas ISO de Python, sin el ORM, igual a la API en semanas,
  celdas, con resultado, ganadas y winrate: sin filtro, `match_type=Ranked`, `map=villa` y `map=consulate` con Unranked. A
  mano: Oregon 2+3+2+1+1+1+0+2 = 12, 8 con resultado, 4 ganadas, 50 %; Bank 1 de 4, 25 %.
- **Sin resultado:** Villa tiene 5 partidas y 1 con resultado: 100 % con `*`, no 20 %.
- **Filtros:** 19 consultas en cada base (`until=foo`, `since=2026-13-40`, `session=999` y `abc`, `map=%00`,
  `days=99999999999` y `-1`, `page=-1`, fechas extremas): todo 200, ningun 500 en el log. Lado, operador y sitio no cambian
  nada; `Ranked` baja de 45 a 26. `trends`, `matches`, `rounds/by-site` y `overview`, 200.
- **Panel:** en Chromium a 1280, 640, 375 y 320 px, consola limpia. Con la base vacia de partidas en la respuesta dice «No hay
  partidas con estos filtros.»; con un 500 falla solo este panel y los otros 22 siguen. Ordenar por una semana y filtrar
  despues no rompe la tabla. El CSV trae las fechas como titulos y los ceros.
- **Mutaciones:** winrate sobre el total, sin `excluded=False` y semanas en orden inverso: las tres con tests en rojo.
- **Bundle:** el chunk inicial no crece (204,48 kB); Tendencias, 41,17 -> 43,27 kB (+5 %), y es perezoso.

Accesibilidad: 0 Critical, 0 Major. Contraste minimo 5,71:1 (el cero atenuado); encabezados con Enter y Espacio, `aria-sort`,
foco visible; la caja con scroll es una region con nombre y foco; botones de 29 px o mas. La pagina se desplaza de costado
en el telefono (843 px) con y sin este panel: es la idea T13. Critica de diseño: a 375 px solo se ve la columna Mapa, y al
desplazar se pierde de que mapa es cada fila; pasa en toda tabla ancha y va como idea a `ALCANCE.md`.

Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (1 idea), validate-data (listo: 4 consultas
iguales, 2 filas a mano, tasa con su `n` a la vista), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia)

## Para el humano

(nada)
