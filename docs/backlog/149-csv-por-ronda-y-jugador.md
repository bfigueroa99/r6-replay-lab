# 149. CSV de tus rondas, un jugador por fila

estado: entregado
candado: -
rama: claude/equipo-dev/149-csv-por-ronda-y-jugador
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: ALCANCE.md H2
archivos: backend/replays/analytics/aggregates.py, backend/replays/export.py, backend/replays/views.py, backend/tests/test_export.py, frontend/src/exportarRondas.js, frontend/src/exportarRondas.test.js, frontend/src/App.jsx, frontend/src/pages/Datos.jsx, frontend/e2e/humo.spec.js, docs/metricas.md, README.md
turnos: po 20261207T1839Z-sf5dbine, arquitecto 20261223T1906Z-r6it12, dev 20261223T2005Z-r6it16, revisor 20261223T2112Z-r6it19, qa 20261223T2137Z-r6it23, release 20261223T2137Z-r6it23

## PR

Titulo: `[equipo-dev][fullstack] CSV de tus rondas, un jugador por fila`

### Que cambia

En Datos, el panel nuevo «Tus rondas en CSV» baja un archivo con una fila por jugador y ronda: los diez de cada ronda que
jugaste, con tu fila marcada y 25 columnas (lado, operador, spawn, bajas, muerte, apertura, trades, clutch...). Sirve para
calcular en pandas o en una planilla lo que la app no calcula. Lleva los filtros que tengas puestos, y lo dice.

### Por que esto y no otra cosa

Ficha 149 (épica exportar, idea H2 de `ALCANCE.md`): el CSV solo bajaba agregados ya hechos. No se tocó el botón de las tablas
(punto y coma, para Excel): este es el camino de scripting que ya tenía `/api/export/`.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega; sobre feb90eb79, mismo código, 1610 tests backend, 568
  vitest y 183 e2e.
- Tests nuevos: `RondasPorJugadorTests` (14: una fila por jugador, cabecera fija y vacía, valores, propio o rival, filtro por
  lado, versiones de mapa, ronda sin ganador, nick que parece fórmula, dos consultas fijas), `exportarRondas.test.js` (5) y el
  e2e «Datos baja tus rondas por jugador».
- QA: las sumas de tu fila dan lo del Resumen con seis combinaciones de filtros; diez consultas borde, todas 200; Chromium a 1280
  y 375 px con teclado y contraste; tres mutaciones, todas en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=1 hallazgo LOW, abierto [revisor] · verificación=PASS [qa]. Todas en pasada
  propia, sin subagentes.
- Skills del repo: testing-strategy, test-driven-development, ux-copy, modern-web-guidance, accessibility-review,
  design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. El archivo se arma en memoria: 65 320 filas (6 MB) tardan 1,2 a 1,4 s. No trae asistencias, score,
armas, daño ni posiciones (el `.rec` no los da). Quedan fuera el feed de bajas (H15) y exportar una sola partida (H16).

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/datos`, panel «Tus rondas
en CSV»: el archivo trae 1320 filas. Con el mapa Bank puesto en Partidas y volviendo a Datos por el menú, 455.

### Verificar en el PC

- En la app de escritorio, «Descargar tus rondas (CSV)» abre el diálogo de guardar.
- En Excel en español, Datos > Desde texto/CSV con ese archivo: `death_elapsed` tiene que quedar por debajo de 200 (41,5 y no
  415). Si sale mal, el texto del panel tiene que decir que el decimal es el punto.

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Hoy el CSV solo baja agregados ya cocinados (por mapa, por operador, por
partida); para mirar algo que la app no calcula hay que abrir la base con una
consola. Con esto se baja, con los filtros de siempre, una fila por jugador y
por ronda de tus rondas (los diez de cada ronda, tu fila marcada) para
analizarlo en una planilla o con pandas.

## Criterios de aceptacion

- [x] `/api/export/?table=round_players` lista la tabla nueva en `tables` y
      baja un CSV con una fila por `RoundPlayer` de las rondas en que jugaste
      que pasan los filtros globales (los mismos de `base_queryset`): tu fila
      y las de los otros nueve jugadores de esa ronda. Test Django con una
      partida de dos rondas de 3 jugadores -> 6 filas.
- [x] Columnas fijas e identificatorias primero: partida (`match_id`,
      `played_at`, mapa con version, `match_type`), `round_number` (base 1,
      como la UI), `side`, `username`, `player_id`, `is_me`, equipo propio o
      rival, `won`, `operator`, `spawn`, `kills`, `died`, `headshots`,
      `opening_kill`, `opening_death`, `trade_kills`, `was_traded`,
      `survived`, `kst`, `one_vx`, `clutch_vs`, `death_elapsed`. Sin
      `assists` ni `score` (el `.rec` ya no los atribuye,
      `docs/formato-rec.md`). Test que fija la cabecera.
- [x] Una partida excluida no aparece (regla de `CLAUDE.md`: la tabla sale de
      `rondas_contables()`), y la ruta queda cubierta por
      `test_excluir_partida.py` como el resto de los CSV.
- [x] Consultas constantes: `assertNumQueries` igual con 1 y con 10 rondas.
- [x] En Datos, un enlace "Descargar tus rondas (CSV)" que apunta a
      `/api/export/?table=round_players` con los filtros globales puestos, y
      su ayuda dice que trae una fila por jugador y ronda; e2e que lo
      encuentra, su `href` y que la respuesta es `text/csv` con la cabecera
      esperada sobre `seed_demo`.
- [x] Fila en `docs/metricas.md` (o en la seccion de exportacion, si existe)
      que dice que trae cada columna y que no trae.

## Fuera de alcance

- El feed de bajas evento por evento (idea H15).
- Exportar una sola partida desde su detalle (idea H16, tramo siguiente).
- Cambiar el boton de CSV de las tablas de la UI (punto y coma, Excel):
  este es el camino de scripting de `export.py`, CSV estandar.
- Columnas que el `.rec` no trae (dano, armas, coordenadas, asistencias).

## Diseno

(arquitecto 20261223T1906Z-r6it12; entero en 15c865ae) `round_players()` en `aggregates.py`, una fila por `RoundPlayer` de las rondas
que pasan `base_queryset` (los filtros eligen rondas por tu fila); cabecera fija tambien sin filas; `username` escapado contra
formulas; panel en Datos que dice que filtros lleva.

## Implementacion

(dev 20261223T2005Z-r6it16; entera en 15c865ae) El diseno completo. Desvio: `won` va vacio en una ronda sin ganador conocido, porque la
columna guarda False para los diez y el archivo la daria por perdida para todos. 12 de 14 tests vistos en rojo antes del codigo.

## Revision

(revisor 20261223T2112Z-r6it19, sobre b9fe1e4f; entera en 15c865ae) Aprobar, con un hallazgo LOW sin corregir: en Excel en español el
decimal de `death_elapsed` puede leerse mal; no se pudo probar en la nube y va a Verificar en el PC. Cinco mutaciones en rojo.

## QA

### QA 2026-12-23 sobre feb90eb79 (qa 20261223T2137Z-r6it23; codigo igual a b9fe1e4f, dev c0a4d7e9 dentro)

`verificar.sh`: VERDE feb90eb79 (1610 tests backend, 568 vitest, 183 e2e).

Servidor real (`runserver`) con tres bases en el scratchpad: vacia, `seed_demo` y una armada con `factories.py`.

- **Criterio 1, una fila por jugador:** `curl "$B/api/export/?table=round_players"`: 1320 filas de tus 203 rondas, lo mismo que un
  `select count(*)` directo; ninguna clave (`match_id`, `round_number`, `player_id`) repetida.
- **Criterio 2, cabecera:** las 25 columnas en orden, tambien con la base vacia (217 bytes, solo la cabecera) y con `sep=;`.
- **Criterio 3, excluida:** la partida excluida, la que tiene rondas sin jugadores y la que no jugaste no salen.
- **Criterio 4, consultas:** `test_consultas_constantes` (2 con 1 y con 10 rondas).
- **Criterio 5, Datos:** en Chromium a 1280 y 375 px, llegando por el menu con mapa y lado puestos: «Lleva los 2 filtros», los dos
  enlaces con su `href`, Enter baja `r6-rondas-por-jugador-20261223.csv` sin salir de la pagina, sin desborde, consola limpia.
- **Criterio 6, `metricas.md`:** cada columna del archivo esta en la fila «Tus rondas en CSV».

**Recalculado:** sumar `is_me=si` da lo del Resumen en rondas, bajas, muertes, headshots, aperturas ganadas y perdidas, KST y
winrate, con seis combinaciones: sin filtros (203, 99, 173, 30, 15, 27, 41,9 %, 57,1 %), `side=Attack` (116, 60, 98...), `map=bank`
(70, 36, 58...), `operator=Ash` (39, 20, 39...), `session=0` (7, 5, 5...) y `map=bank&side=Defense` (30, 14, 26...). Las bajas y
muertes de los diez suman 606 y 817, igual que en SQL.
**Bordes, todos 200 y sin traza en el servidor:** `until=foo`, `since=2026-13-45`, `page=-1`, `map=`, `side=`, `session=99`,
`session=abc`, `days=-1`, `operator=%00`, `operator='`. Un POST da 403; una tabla que no existe, 400. Un nick con coma, comillas y
salto de linea vuelve entero al leerlo con `csv`; `=HYPERLINK(...)` sale con apostrofo; ronda sin ganador, `won` vacio;
operador y spawn vacios, celdas vacias.
**Mutaciones,** tres, todas en rojo: ronda desde 0 (5 tests), quitar `@` de los nicks (1) y la consulta sin `base_queryset` (4,
entre ellos la guardia de `test_excluir_partida.py`).
**Tamaño:** el chunk inicial pasa de 204 605 a 204 632 bytes.

Sin hallazgos nuevos. El LOW de la revision (decimales en Excel) sigue sin poder probarse aca: queda en Verificar en el PC.

**Deuda mirada en el diff** (de turno: tech-debt; impacto + riesgo por 6 menos esfuerzo): la lista de prefijos de formula vive dos
veces, en `_sin_formula` y en `textoParaPlanilla` (1+2 por 5 = 15): son dos lenguajes, el comentario de una nombra a la otra y cada
una tiene su test. No pide ficha.

Skills: tech-debt (de turno, skillsf99).
Skills del repo: accessibility-review (0 hallazgos: contraste 5,71:1 en la nota y 12,92:1 en los botones, 28 px de alto, foco visible y
en orden), design-critique (0: sigue a los otros paneles de Datos), validate-data (los valores de arriba; sin promedio de
promedios ni tasas), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: los seis criterios con su salida)

## Para el humano

(nada)
