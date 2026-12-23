# 164. Tu tendencia, sin el ruido de cada partida

estado: entregado
candado: -
rama: claude/equipo-dev/164-tendencia-sin-el-ruido-de-cada-partida
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 2
fuente: ALCANCE.md E26 (revision de los graficos con la skill create-viz)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_aggregates.py, frontend/src/tendenciaPorPartida.js, frontend/src/tendenciaPorPartida.test.js, frontend/src/components/EvolucionChart.jsx, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/accesibilidad.spec.js, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2127Z-r6it22, revisor 20261223T2139Z-r6it24, qa 20261223T2230Z-r6it26, release 20261223T2230Z-r6it26

## PR

Titulo: `[equipo-dev][fullstack] Tu tendencia de diez partidas en los gráficos por partida`

### Que cambia

«Evolución por partida» (Inicio) y «Por partida» (Tendencias) dibujan ahora una línea con tus últimas 10 partidas juntas, y cada
partida queda detrás como un punto tenue: se ve si subes o bajas sin que una partida de 7 rondas sacuda el gráfico. Una nota dice
cuántas rondas junta la línea, y con menos de 10 partidas, cuántas faltan. El tooltip suma las rondas de cada partida.

### Por que esto y no otra cosa

Ficha 164 (épica progreso, idea E26 de `ALCANCE.md`): con 7 rondas, el winrate de una partida se mueve 19 puntos por azar; con 70,
unos 6. Se juntan las rondas y no se promedian los porcentajes de cada partida. Se descartó una segunda línea tenue por métrica:
en Tendencias daba seis trazos.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega; sobre c7647958e, mismo código, 1643 tests backend, 597
  vitest y 192 e2e.
- Tests nuevos: `TendenciaPorPartidaTests` (9: rondas juntas contra `totals()`, menos de 10, partidas anteriores al `limit`, orden
  a igual fecha, filtros, excluida, consultas fijas, sin ventana, API), `tendenciaPorPartida.test.js` (8) y el e2e «la tendencia
  junta diez partidas en Inicio y en Tendencias».
- QA: 386 filas recalculadas desde SQLite con seis combinaciones de filtros, 0 diferencias; bordes todos 200; Chromium a 1280 y
  375 px; tres mutaciones, todas en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=1 hallazgo LOW, abierto [revisor] · verificación=PASS [qa]. Todas en pasada propia, sin
  subagentes.
- Skills del repo: statistical-analysis, dataviz, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  accessibility-review, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. El Coach y el CSV «por-partida» dan lo mismo; en el CSV solo se fija el orden de dos partidas con la misma
fecha. En Tendencias el Rating pasa de amarillo a azul, para distinguirlo del winrate. Dos valores seguidos comparten 9 de 10
partidas: una racha se nota tarde, y `metricas.md` lo dice. Queda el LOW de la revisión: los puntos tienen contraste 2,4:1 (T37).

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver` y abrir `http://127.0.0.1:8000/` y `/tendencias`: la nota dice
«Línea: tus últimas 10 partidas juntas (70 rondas en la última)». Con `?map=border`, «Falta 1 partida para ver tu tendencia de 10.».

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Los graficos por partida del Inicio y de Tendencias suman una linea con tus ultimas 10 partidas juntas, y cada partida
queda detras, tenue: se ve si subes o bajas. Hoy cada punto sale de una sola partida, unas 7 rondas, y la linea salta
aunque juegues igual.

## Criterios de aceptacion

- [x] Cada fila de `by_match` (`/api/trends/`) trae, para la ventana de esa partida y las 9 anteriores con los mismos
      filtros, winrate de rondas, KST, KPR y rating, y las rondas que la forman. Se calculan juntando las rondas, no
      promediando los porcentajes de cada partida. Test con una partida de 4 rondas y otra de 12.
- [x] Con menos de 10 partidas en la ventana el valor es `null`, no una media mas corta. Las primeras filas que se
      devuelven usan las partidas anteriores al `limit` si existen. Test de los dos casos.
- [x] Los filtros globales aplican, una partida excluida no entra en ninguna ventana y la cantidad de consultas no crece
      con las partidas. Test.
- [x] En «Evolución por partida» (Inicio) y «Por partida» (Tendencias) la ventana es la linea principal y la partida
      suelta queda tenue, distinguibles sin depender del color. El tooltip dice mapa, fecha y rondas de la partida.
- [x] Con menos de 10 partidas el grafico se ve como hoy, con una nota que dice cuantas faltan para la tendencia.
- [x] e2e en las dos paginas con `seed_demo` y consola limpia. Fila nueva en `docs/metricas.md` con la ventana y como se
      juntan las rondas.

## Fuera de alcance

- Elegir el tamaño de la ventana en la pantalla.
- «Por día de juego» (idea T29) y abrir la partida desde un punto (idea E27).
- Decir si la subida es real: eso ya lo hace «Tu forma contra tu historial» (ficha 110), con su banda de ruido.
- Sumar otra tarjeta: se cambian los dos graficos que ya estan.

## Notas del PO

- Por que 10: con un winrate real de 50 %, el error tipico de una partida de 7 rondas es de 19 puntos; con 70 rondas,
  de 6. Es ademas la cantidad que ya usan la forma reciente y la comparacion de periodos.
- Medido con `seed_demo` en dev c0a4d7e9: el rating salta de 0.38 a 1.78 entre dos partidas seguidas.
- `trend_by_match` tambien alimenta el CSV «por-partida» (`export.py`) y una señal del Coach (`coach.py`): las columnas
  que ya existen no cambian de lugar ni de valor; si las nuevas van al CSV, van al final.

## Diseno

(arquitecto 20261223T2112Z-r6it19; entero en 9e1044fa) La ventana es un argumento de `trend_by_match` que solo pasa la vista; `trend`
por fila sobre las rondas crudas, en las mismas tres consultas. Partida suelta como punto, cuadrado en el KST; Rating en azul; un
solo `EvolucionChart` para los dos graficos.

## Implementacion

(dev 20261223T2127Z-r6it22; entera en 9e1044fa) El diseno completo. Desvios: reusa `_fold` en vez de `_juntar_partidas`; el tooltip sale
de los puntos porque recharts deja en blanco una fila nula; `filasDeSerie` arma el numero y la etiqueta para las dos paginas.

## Revision

(revisor 20261223T2139Z-r6it24, sobre 1592e523; entera en 9e1044fa) Aprobar, con un hallazgo LOW sin corregir: los puntos quedan a
2,4:1 y con 4 px casi no se distingue el cuadrado (idea T37). Recalculo por SQL sin diferencias; tres mutaciones en rojo.

## QA

### QA 2026-12-23 sobre 1592e523 (qa 20261223T2230Z-r6it26)

`verificar.sh`: VERDE c7647958e (1643 tests backend, 597 vitest, 192 e2e). Todos los criterios cumplen.

**Base de prueba** (`factories.py`, azar con semilla 26, en el scratchpad): 45 partidas y 428 rondas tuyas, de 1 a 15 por partida, dos
excluidas, dos con la misma fecha y una entera de rondas sin ganador; sin nulos ni pares ronda y jugador repetidos.

1. **Ventana sobre rondas juntas.** Recalculo aparte, ronda por ronda desde SQLite (tambien el rating, con sus pesos), contra
   `/api/trends/` con `limit` 1, 3, 40 y 200, sin filtro y con `side=Attack`, `side=Defense`, `operator=Ash`, `map=club-house` y
   `map=border`: 386 filas, 0 diferencias. Dos a mano: la ultima sin filtro, 65 de 104 rondas = 62,5 % y 188 bajas / 104 = 1,81;
   con `operator=Ash`, 15 de 21 = 71,4 %.
2. **`null` bajo 10 y partidas anteriores al `limit`.** `limit=1` trae la fila con tendencia; con 43 partidas la traen 34. Con Border
   (10 justas) solo la ultima.
3. **Filtros, excluidas y consultas.** El recalculo de arriba deja fuera las dos excluidas; tres consultas (test).
4. **Linea y puntos.** Chromium a 1280 y 375 px, en las dos paginas: linea, puntos y cuadrados en el KST. Tooltip de la primera
   partida: «Club House · 09-01 20:00 · 15 rondas», «Rondas ganadas % : — (esta partida 27)».
5. **Menos de 10.** `?map=oregon&operator=Ash` (9): grafico de siempre y «Falta 1 partida para ver tu tendencia de 10.».
6. **Consola limpia** en las 12 cargas; e2e y filas de `metricas.md`, presentes.

**Bordes**, con esa base y con una vacia: `until=foo`, `limit=-1`, `0`, `abc`, `999999` y `%00`, filtros vacios, `map=nada`,
`session=foo`, `days=99999999999`, y las vecinas `overview`, `coach`, `compare` y `matches/?page=-1`: 200, sin errores en el log.

**Contra dev, misma base:** Coach, Inicio y comparacion identicos byte a byte. El CSV «por-partida» trae las mismas filas y columnas; solo
cambian de orden las dos partidas con la misma fecha, por el desempate por id del diseno.

**Mutaciones:** promediar porcentajes, ventana sin los filtros y nota o tooltip mal cortados: caen 1, 2 y 2 tests. Deshechas.

**Chunk inicial:** 206,0 kB contra 205,0 en dev (+0,5 %); recharts sigue fuera.

Skills: explore-data (de turno, skillsf99: perfil de la base sembrada antes de afirmar numeros; de ahi las rondas por partida, la
ronda sin ganador y las fechas repetidas).
Skills del repo: accessibility-review (0 Critical, 0 Major; Minor: puntos a 2,4:1, ya es la idea T37; la nota da 5,7:1 y las lineas
6,6:1 o mas. De antes: el grafico no se lee con teclado, E29, y la pagina se desplaza de costado a 375 px igual que en dev, T13),
validate-data (tasa con su `n` a la vista, sin promedio de promedios, denominador fijo; 2 valores a mano), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, criterio por criterio, sin subagente)

## Para el humano

(nada)
