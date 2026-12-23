# 164. Tu tendencia, sin el ruido de cada partida

estado: aprobado
candado: -
rama: claude/equipo-dev/164-tendencia-sin-el-ruido-de-cada-partida
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 2
fuente: ALCANCE.md E26 (revision de los graficos con la skill create-viz)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_aggregates.py, frontend/src/tendenciaPorPartida.js, frontend/src/tendenciaPorPartida.test.js, frontend/src/components/EvolucionChart.jsx, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/accesibilidad.spec.js, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2127Z-r6it22, revisor 20261223T2139Z-r6it24, qa 20261223T2230Z-r6it26

## PR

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

(arquitecto 20261223T2112Z-r6it19, sobre dev c0a4d7e9) Filtros duros: pasa (columnas ya guardadas; GET, sin red, dependencias,
migracion ni `recompute`). Probado en un spike descartado, con capturas a 1280 y 375 px sobre `seed_demo` con tus rondas al azar.

**Decisiones.**
1. *La partida suelta va como punto, sin linea.* Otra linea tenue por metrica daba seis trazos en Tendencias; punto contra
   linea se distingue sin color y a 375 px se lee.
2. *El CSV no cambia.* La ventana es un argumento de `trend_by_match` que solo pasa la vista: `export.py` y `coach.py` lo llaman
   sin el y reciben las mismas claves.
3. *El Rating de «Por partida» pasa de `#d29922` a `#4aa8ff`.* Hoy lo separa del naranja del winrate solo el punteado
   (validador de dataviz: ΔE 8,7 a vista normal y 2,2 en protan), y un punto no puede ir punteado. Con el azul, 26 a vista
   normal. Naranja y verde (winrate y KST, ya eran asi) dan 5,1 en protan: por eso los puntos del KST son **cuadrados**.
4. *Un solo componente para los dos graficos*: `EvolucionChart` recibe las metricas y Tendencias lo reusa.

**Regla.** Ventana de una fila = esa partida y las 9 anteriores **con los mismos filtros**, por `played_at` y, a igual fecha, por id
(hoy el empate no esta fijado: se suma `-round__match_id` al orden). Sobre las rondas juntas: `winrate` = ganadas / rondas,
`kst_pct` = rondas KST / rondas, `kpr` = bajas / rondas y `rating` = suma de (`rating_points` de la partida × sus rondas) /
rondas / `rating_baseline()`. Se usan los valores **crudos** de la consulta, antes de `derive`, que ya redondea. El denominador
del winrate es el de cada partida hoy (una ronda sin ganador cuenta como no ganada).

**Lo que hay que decir (statistical-analysis).** Dos puntos seguidos comparten 9 de 10 partidas: la linea es suave por
construccion y una racha se nota tarde. Dos puntos solo son independientes a 10 partidas de distancia. Y 10 partidas no son
siempre 70 rondas: con `side=Attack` son 40 y con un operador, 13. Bajo `MUESTRA_CORTE` (30) la nota dice «pocas rondas».

**API.** `/api/trends/` suma `match_window: 10` y cada fila de `by_match`, `trend`: `null` sin 10 partidas en la ventana, o
`{"rounds", "winrate", "kst_pct", "kpr", "rating"}`. Tres consultas, como hoy: se piden `limit + 9` partidas y se devuelven `limit`.

**Archivos:**
- `backend/replays/analytics/aggregates.py`: `VENTANA_TENDENCIA = 10`; `trend_by_match(limit=40, ventana=None, **filters)`; helper
  `_juntar_partidas(crudas, baseline)`. Sin `ventana`, ni la clave `trend` ni partidas de mas.
- `backend/replays/views.py`, `trends`: `ventana=agg.VENTANA_TENDENCIA` y `match_window`.
- `backend/tests/test_aggregates.py`, clase `TendenciaPorPartidaTests`: `test_junta_las_rondas_y_no_promedia_las_partidas` (una
  partida de 4 rondas ganadas y otra de 12 perdidas, con ventana 2: 25 % y no 50 %; y el rating igual a `totals()` sobre esas
  partidas); `test_sin_diez_partidas_no_hay_tendencia` (9 y 10); `test_la_ventana_usa_partidas_anteriores_al_limite` (12
  partidas, `limit=2`: las dos con tendencia); `test_los_filtros_aplican_a_la_ventana` (lado); `test_excluida_no_entra_en_ninguna_ventana`;
  `test_consultas_constantes` (3 con 10 y con 30 partidas); `test_sin_ventana_la_fila_no_cambia` (claves de hoy: Coach y CSV).
- `frontend/src/tendenciaPorPartida.js` + `.test.js`, sin React: `conTendencia(series)` (alguna fila con `trend`);
  `notaTendencia(series, ventana)`: con menos, «Faltan 3 partidas para ver tu tendencia de 10.» (y singular); con tendencia,
  «Línea: tus últimas 10 partidas juntas (70 rondas en la última). Puntos: cada partida.», mas «, pocas rondas» bajo 30; y
  `valorTooltip(fila, metrica)`: «44 (esta partida 57)» con tendencia, «57» sin ella, y «— (esta partida 57)» en las 9 primeras.
- `frontend/src/components/EvolucionChart.jsx`: props `series` y `metricas` (`{key, name, color, eje, dash, digitos, punto}`).
  Con tendencia, por metrica: una `<Line dataKey="trend.<key>">` con el nombre, color y punteado de hoy, `type="linear"` (el
  `monotone` dibuja curvas que no estan en los datos), y otra solo de puntos (`strokeWidth={0}`, radio 2, opacidad 0.45,
  `legendType="none"`, `tooltipType="none"`, `isAnimationActive={false}`). Un punto de radio 4 cierra cada linea en la ultima
  partida: **sin el, con 10 partidas justas la ventana es un solo valor y no se ve nada** (visto en el spike con `map=bank`). Sin
  tendencia, el grafico de hoy. El tooltip suma las rondas: «Bank · 08-04 11:00 · 7 rondas», y una fila por metrica (con las
  seis tapaba medio grafico).
- `frontend/src/pages/Dashboard.jsx` y `Trends.jsx`: pasan `metricas` y muestran la nota bajo el `hint`. En Trends se va el
  `<LineChart>` de «Por partida» (los imports de recharts siguen: los usan los otros graficos).
- `frontend/e2e/accesibilidad.spec.js`, helper `lineas`: mira `path.recharts-line-curve:not([stroke-width="0"])`; si no, los
  trazos invisibles de los puntos entran en la lista. Las leyendas y los punteados que afirma no cambian.
- `frontend/e2e/humo.spec.js`: `la tendencia junta diez partidas en Inicio y en Tendencias`: la nota con las rondas que da la API, y
  un filtro con menos de 10 (Border tiene 9): dice que falta 1. Consola limpia en las dos.
- `docs/metricas.md`: fila **Tendencia por partida**, con la regla, lo de los puntos que comparten partidas y el aviso de 30.

**Orden:** tests de Django en rojo -> agregado y vista -> vitest -> helper -> componente -> paginas -> e2e -> metricas.

**Puede romperse:** el tamaño del chunk inicial no (recharts ya es perezoso en las dos). 158 y 159 tocan `aggregates.py`, `views.py`,
`test_aggregates.py`, `humo.spec.js` y `metricas.md`: conflicto de contexto, no de logica.

**Verificacion manual:** la ultima fila de `by_match` contra `/api/overview/` con `since` en la fecha de la decima partida mas nueva: mismo
winrate, KST, KPR y rating (en el spike, 70 rondas, 47,1 %, 65,7 %, 1,23 y 1,11 por las dos vias). Captura a 375 px.

**Fuera, a `ALCANCE.md` (T31):** los dos ejes y el naranja con verde de los graficos de Tendencias.

Skills: create-viz (de turno, skillsf99: tendencia = linea, precision del numero, leyenda que no tapa; de ahi salen el
cierre de la linea y no juntar seis trazos).
Skills del repo: statistical-analysis (ponderar por rondas, solapamiento de ventanas, `n` a la vista), dataviz (forma, y paleta
validada con su script: el Dev la vuelve a correr si cambia un color), testing-strategy (regla y consultas en Django, textos en vitest, dibujo en e2e)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2127Z-r6it22, sobre dev 9594fa73 fusionado, con la 158 y la 159) El diseno completo, sin migracion, `recompute` ni
dependencias.

**Criterio -> test** (`TendenciaPorPartidaTests`, 9, salvo aviso):
- Junta las rondas: `test_junta_las_rondas_y_no_promedia_las_partidas` (4 y 12 rondas; las cinco cifras iguales a `totals()`).
- `null` y partidas anteriores al `limit`: `test_sin_diez_partidas_no_hay_tendencia`, `test_la_ventana_usa_partidas_anteriores_al_limite`.
- Filtros, excluidas y consultas: `test_los_filtros_aplican_a_la_ventana`, `test_excluida_no_entra_en_ninguna_ventana`,
  `test_consultas_constantes` (3 con 10 y con 30).
- Linea, puntos, tooltip y nota: `tendenciaPorPartida.test.js` (8) y el e2e `la tendencia junta diez partidas en Inicio y en
  Tendencias`, que tambien mira Border (9 partidas) y el tooltip de la primera partida, con la consola limpia.
- Coach y CSV sin cambios: `test_sin_ventana_la_fila_no_cambia`. El orden a igual fecha: `test_a_igual_fecha_ordena_por_id`.

**Desvios del diseno:**
- **Sin `_juntar_partidas`**: `_fold` ya suma filas crudas por partida y pondera `rating_points` por sus rondas. Es la misma regla.
- **El tooltip sale de los puntos y no de la linea** (`tooltipType` al reves de lo escrito): recharts no llama al `formatter` con un
  valor nulo, y las nueve primeras partidas quedaban como «Rondas ganadas % :» en blanco. Lo fija el e2e.
- `filasDeSerie` (agregado) arma el numero y la etiqueta para las dos paginas, que lo hacian cada una a su modo.

**Comprobado aparte:** con `side=Attack` y con `operator=Ash`, la ultima ventana (34 y 23 rondas) y `/api/overview/` desde la decima
partida dan las mismas cinco cifras. Tres mutaciones en rojo: sin partidas de mas, ventana corta y orden sin desempate. Capturas
a 1280 y 375 px, con 26, 12 y pocas rondas. Chunk inicial sin recharts, como antes.

`verificar.sh`: VERDE 0a1d2d9b5 (1629 tests backend, 592 vitest, 191 e2e).

Skills: tech-debt (de turno, skillsf99: un grafico y dos copias de la etiqueta en vez de tres; `_fold` en vez de otra suma).
Skills del repo: test-driven-development (rojo antes del codigo: 7 de 9 en Django, el archivo de vitest), modern-web-guidance
(`accessibility`, graficos: la nota en texto junto al grafico; la tabla alternativa que pide es una idea aparte), ux-copy (nota y tooltip, singular incluido), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

### Revision 2026-12-23 sobre 1592e523 (revisor 20261223T2139Z-r6it24)

Rama fusionada con dev (la 149) sin conflictos. `verificar.sh`: VERDE 1592e523f (1643 tests backend, 597 vitest, 192 e2e).

**Hallazgos (estandares, a ciegas del plan):**

- [estilo] [LOW] frontend/src/components/EvolucionChart.jsx:24
  Que pasa: los puntos de cada partida quedan a unos 2,4:1 contra el fondo del panel (WCAG 1.4.11 pide 3:1) y con 4 px de lado
  casi no se distingue el cuadrado del KST del circulo.
  Como reproducirlo: `#ff8a3d`, `#3fb950` y `#4aa8ff` con `fillOpacity` 0.45 sobre el fondo del panel; captura de Tendencias a 1280 px.
  Arreglo sugerido: `fillOpacity` 0.6 (el naranja pasa a unos 3,4:1) y cuadrado de 5 px. No frena: el dato es secundario, la
  linea no depende de el y el tooltip lo dice en texto.

Veredicto: aprobar.

**Intencion (contra los criterios):**
1. Ventana sobre rondas juntas. Recalculo por SQL directo de rondas, winrate, KST y KPR en cada fila, sobre `seed_demo` con tus
   resultados al azar (semilla 4), una partida excluida, dos con la misma fecha y una de una sola ronda: 0 diferencias con
   `limit` 5, 60 y 200, sin filtro, con `side=Attack` y con `operator=Mute`. El rating lo cubre `totals()` en el test. Cumple.
2. `null` bajo 10 partidas y partidas anteriores al `limit`: con `limit=5`, las 5 filas traen tendencia. Cumple.
3. Filtros, excluida y consultas (3 fijas): tests y el recalculo de arriba. Cumple.
4. Linea contra puntos, sin depender del color; el tooltip dice mapa, fecha y rondas: Chromium a 1280 y 375 px. Cumple.
5. Con menos de 10: `?session=0` dice «Faltan 9 partidas para ver tu tendencia de 10.». Cumple.
6. e2e en las dos paginas, consola limpia y filas en `metricas.md`. Cumple.

**Parametros borde:** `limit=-1`, `0` y `abc`, `until=foo`, `session=foo`: 200, sin errores en el log.

**Tests que prueban lo que dicen.** Tres mutaciones, todas caen y se deshicieron: aceptar una ventana corta, correr la ventana una
partida y otra base para el rating. El Coach (`coach.py:806`) y el CSV (`export.py:29`) siguen llamando sin ventana.

`archivos:` coincide con el diff.

Skills: tech-debt (de turno, skillsf99: mirar si el diff suma deuda; no: `EvolucionChart` reemplaza dos graficos y reusa `_fold`).
Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo LOW (pasada propia en dos ejes con `revision.md`, sin subagente) · verificación=—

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
