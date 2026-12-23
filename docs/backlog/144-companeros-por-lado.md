# 144. Compañeros por lado

estado: aprobado
candado: release 2026-12-23T20:01Z
rama: claude/equipo-dev/144-companeros-por-lado
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C10
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_companeros_por_lado.py, frontend/src/companerosPorLado.js, frontend/src/companerosPorLado.test.js, frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1646Z-r6it01, dev 20261223T1803Z-r6it10, revisor 20261223T1906Z-r6it12, qa 20261223T1929Z-r6it14

## PR

## Que gana quien usa la app

En Compañeros, tu winrate de ronda y tu rating con cada compañero habitual
partidos en ataque y defensa, en la misma tabla: hay duos que funcionan
atacando y se hunden defendiendo, y el numero junto los esconde. Hoy hay que
poner el filtro de lado y comparar dos pantallas a ojo.

## Criterios de aceptacion

- [ ] El agregado de sinergia (`teammate_synergy` o una vecina) devuelve
      por compañero, ademas del total, `attack` y `defense` con
      `rounds`, `won`, `winrate` y `rating` de tus rondas con el en ese
      lado (el lado de tu fila, `RoundPlayer.side`). Test con un compañero
      con 3 rondas de ataque ganadas y 2 de defensa perdidas.
- [ ] La suma de rondas de ataque y defensa de un compañero es su total
      menos las rondas de lado vacio. Test.
- [ ] Los filtros globales aplican igual que hoy; con el filtro de lado
      puesto, la columna del otro lado queda en 0 y la UI la muestra como
      `—`. Test de API con `side=Attack`.
- [ ] En la pagina Compañeros, columnas por lado (o un selector Total /
      Ataque / Defensa en la tabla) con aviso de muestra chica por lado,
      con el mismo corte de rondas que la tabla ya usa. e2e con
      `seed_demo`: los numeros de un compañero salen de la API y la consola
      queda limpia.
- [ ] La fila de Compañeros en `docs/metricas.md` dice como se parte por
      lado.

## Fuera de alcance

- Lado por compañero en su perfil (`/jugadores/<id>`).
- Grupos exactos de compañeros (C1).
- Cambiar el minimo de rondas de la tabla.

## Diseno

(arquitecto 20261223T1646Z-r6it01, sobre dev 2a90e19) Filtros duros: pasa (columnas de `RoundPlayer` ya calculadas al importar;
sin red, POST, dependencias, migracion ni `recompute`). Una forma obvia: sin arena ni consenso.

**Implementar despues de que #141 se mergee**: comparte `Teammates.jsx` con la rama de la 141 (`implementado`).

**Premisas revisadas.** (1) Sinergia no tiene rating hoy: el rating que pide la ficha es el **tuyo** en las rondas
con el, como **Con y sin** del perfil; `Sus bajas` y `Su KPR` siguen siendo de el. (2) `teammate_synergy` alimenta el
CSV `teammates` (`export.py:32`): meterle dicts por lado ensuciaria el archivo. Va una funcion vecina y la fila de
Sinergia no cambia.

**Regla** (va a `metricas.md`). Tus filas filtradas (`base_queryset`), cada una cruzada con los compañeros de su
equipo en esa ronda (`is_me=False`, mismo `team_index`), agrupadas por jugador (`player_id`, no el nick) y por
`RoundPlayer.side` **tuyo**. Por lado: `rounds`, `rounds_won` (`won=True`), `winrate` = ganadas / rondas (la regla de
Sinergia) y `rating` = promedio de `rating_points_expr()` de tus filas / `rating_baseline()`, el mismo 1.00 del resto
de la app. Una ronda sin lado cuenta en el total y en ninguna columna. Sale el compañero con `rounds >= min_rounds` en
**total** (los mismos de Sinergia); un lado con rondas pero menos que ese minimo sale con `*`; uno sin rondas es `—`.

**Referencia (statistical-analysis).** Atacar y defender tienen winrates de base distintos: 45 % en ataque contra
55 % en defensa puede ser solo el juego. Por eso la respuesta trae `me`, tu winrate y tu rating por lado con los
mismos filtros, y el panel los dice en una linea. Sin veredicto por fila: con 25 rondas por lado un winrate se mueve
±10 puntos (un error estandar), y partir por lado deja la mitad de la muestra.

**Archivos:**
- `aggregates.py`, debajo de `teammate_synergy`: `teammate_synergy_by_side(min_rounds: int = 10, **filters) -> dict`
  -> `{"min_rounds", "me": {"attack": celda, "defense": celda}, "rows": [{"player_id", "username", "rounds",
  "attack": celda, "defense": celda}]}`, `celda = {"rounds", "rounds_won", "winrate", "rating", "low_sample"}`
  (`rating` con 2 decimales, `None` sin rondas; `low_sample` = `0 < rounds < min_rounds`). Consulta probada en un
  spike sobre `seed_demo`:
  `base_queryset(**filters).filter(round__players__is_me=False, round__players__team_index=F("team_index"))
  .values("round__players__player_id", "round__players__player__username", "side").annotate(rounds=Count("id"),
  won=Count("id", filter=Q(won=True)), puntos=Avg(rating_points_expr())).order_by()`.
  Las dos condiciones van en **un** `filter`: en dos, Django abre dos JOIN y multiplica las filas. Sumar en Python por
  jugador, cortar por total y ordenar por `-rounds`, nombre. `me` con otra consulta igual sin el cruce. Tres
  consultas en total (baseline, `me`, filas); `rating_baseline()` una sola vez.
- `views.py`, `teammates()`: clave `"synergy_by_side"` con el mismo `_min_rounds(request, 10)` que `synergy`.
- `backend/tests/test_companeros_por_lado.py` (`TestCase`, `factories.py`):
  `test_parte_por_tu_lado` (3 de ataque ganadas y 2 de defensa perdidas -> 3/3 100.0 y 2/0 0.0);
  `test_los_lados_suman_el_total_menos_las_rondas_sin_lado` (una ronda con `side=""`: `make_round(side="")`);
  `test_el_total_es_el_de_sinergia` (mismos jugadores y `rounds` que `teammate_synergy`, con y sin filtro de mapa);
  `test_el_rating_es_el_tuyo_en_esas_rondas` (tus bajas distintas por lado; igual a `totals()` de esas rondas; cambiar
  las bajas del compañero no lo mueve);
  `test_dos_companeros_en_la_misma_ronda_no_duplican` (cada uno con sus rondas y `me` con las tuyas, una vez);
  `test_un_rival_no_cuenta`; `test_un_cambio_de_nick_no_parte_la_fila`;
  `test_muestra_chica_por_lado_en_el_borde` (min 3: 2 avisa, 3 no, 0 no);
  `test_filtro_de_lado_deja_el_otro_en_cero` (API con `side=Attack`: `defense` con 0 rondas y `winrate` nulo);
  `test_sin_datos_no_rompe`; `test_consultas_constantes` (`assertNumQueries(3)` con 1 y con 3 compañeros);
  `test_el_csv_de_companeros_no_cambia_de_columnas` (cabecera de `/api/export/?table=teammates` sin `attack`).
- `frontend/src/companerosPorLado.js`: `filasPorLadoDeCompanero(data)` aplana para `DataTable` (`attack_winrate`,
  `attack_rounds`, `attack_rating`, `attack_low`, y lo mismo con `defense`; `[]` sin datos); `textoCeldaLado(winrate,
  rounds)` -> «58% (60)» o «—»; `textoTuLado(me)` -> «Tú, con todos: 52% en ataque (rating 1.02) y 49% en defensa
  (rating 0.98).», sin el lado que no tenga rondas, y `''` sin ninguno. Vitest de los tres, con un lado vacio.
- `frontend/src/pages/Teammates.jsx`, dentro del panel Sinergia, debajo de su tabla: `<h3>` «Por lado», la linea de
  `textoTuLado` como `note` y una `DataTable`: Compañero (enlace, como arriba), Ataque (`attack_winrate`, con
  `textoCeldaLado` y `*` de `muestra-chica`), Rating en ataque (`digits: 2`), Defensa, Rating en defensa; `help` del
  rating: «Tu rating en las rondas con esa persona de ese lado; 1.00 es tu ronda típica.». `initialSort` `rounds`
  descendente, `csvName` `companeros-por-lado`, `csv` de Ataque y Defensa con el mismo texto de la celda. Nota al pie
  si hay `*`: «* menos de {minRounds} rondas de ese lado: puede ser varianza.». Usa el selector del panel. Tabla
  aparte y no seis columnas mas en Sinergia: esa ya tiene seis y en 390 px se desplaza. Sin filas, no se muestra (la
  de arriba ya dice que nadie llega).
- `frontend/e2e/humo.spec.js`: `Compañeros muestra la sinergia por lado`: panel por el heading «Sinergia», segunda
  tabla con tantas filas como `synergy_by_side.rows` (3 con `seed_demo`), la de Nico con «100% (60)», 1.07,
  «0% (42)» y 0.99, y la linea con tus dos lados; con `?side=Attack` en la URL, su celda de Defensa es «—»; consola
  limpia. `seed_demo` gana todo lo que ataca y pierde lo que defiende: los porcentajes son de la demo.
- `docs/metricas.md`: en `## Cortes`, fila **Compañero por lado** debajo de **Compañero** con la regla y la referencia
  de arriba; en `## Muestra minima`, «Compañero por lado | el selector de Sinergia sobre el total para salir; el mismo
  numero por lado: no se oculta, se avisa con * |».

**Orden:** tests Django en rojo -> agregado -> clave en la vista -> vitest -> helpers -> tabla -> e2e ->
`metricas.md`.

**Puede romperse:** un e2e que cuente filas de `table` en el panel Sinergia tomaria las dos tablas (hoy ninguno lo
hace; acotar a `.first()` si la 141 agrega uno). `test_excluir_partida.py` ya cubre `/api/teammates/`.

**Verificacion manual:** `seed_demo` + `runserver`, `/companeros`: «Por lado» bajo Sinergia con 3 filas; con «50+
rondas», Nico sigue (102 en total) y su Defensa lleva `*` (42). En el PC: que Ataque + Defensa de un compañero sume
sus «Rondas juntos».

Skills: no aplica (agregado con precedente `teammate_synergy` y rating del repo).
Skills del repo: statistical-analysis (referencia por lado porque las bases difieren, `n` en cada celda, promedio sobre rondas y no de promedios, sin veredicto con la muestra partida), testing-strategy (regla, cruce y API en `TestCase`; textos en vitest; tabla y filtro en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T1803Z-r6it10, sobre dev 7570ee1, que ya trae la 141) El diseno completo: `teammate_synergy_by_side` debajo de
`teammate_synergy`, la clave `synergy_by_side` en `/api/teammates/`, `companerosPorLado.js`, la tabla «Por lado» dentro del
panel Sinergia y las dos filas de `metricas.md`. Sin migracion, `recompute`, ni cambios en el CSV `teammates`.

**Criterio -> test** (`test_companeros_por_lado.py`, 13):
- Agregado por lado: `test_parte_por_tu_lado`, `test_el_rating_es_el_tuyo_en_esas_rondas`, `test_un_rival_no_cuenta`,
  `test_dos_companeros_en_la_misma_ronda_no_duplican`.
- Suma de lados: `test_los_lados_suman_el_total_menos_las_rondas_sin_lado`, `test_el_total_es_el_de_sinergia`.
- Filtro de lado: `test_filtro_de_lado_deja_el_otro_en_cero` (API) y el e2e con `?side=Attack` (celdas en `—`).
- Panel y muestra chica: `test_muestra_chica_por_lado_en_el_borde`, `companerosPorLado.test.js` (7) y el e2e
  «Compañeros muestra la sinergia por lado» (3 filas, la de Nico, la linea tuya, el `*` con 50+ y consola limpia).

**Desvios del diseno:**
- Los puntos del rating se suman y se dividen al final, en vez de `Avg` por grupo: da el mismo numero.
- Se agrego `test_tu_referencia_cuenta_tambien_las_rondas_sin_el`: fija que `me` no es solo lo jugado con habituales.
- El minimo de la nota al pie sale de la respuesta y no del selector, para que no cambie antes que la tabla.

**Comprobado aparte:** recuento propio en Python, ronda por ronda, contra el agregado: igual en `seed_demo` y en la misma base
revuelta (compañeros pasados a rival, una partida excluida), sin filtro, con Defensa y con un operador. Ocho mutaciones, las
ocho en rojo: sin `team_index`, los dos `filter` separados, el `*` en 0 y en el borde, el corte por total, los puntos sin
dividir, el orden y las rondas sin lado. A 390 px la pagina no desborda y cada tabla es una region con nombre propio.

`verificar.sh`: VERDE 730b7791f (1557 tests backend, 540 vitest, 171 e2e).

Skills: no aplica (agregado con precedente `teammate_synergy` y rating del repo).
Skills del repo: test-driven-development (rojo antes del codigo: 17 errores por `teammate_synergy_by_side` inexistente y vitest sin `companerosPorLado.js`), modern-web-guidance (busqueda: `responsive-table`, sin cambios: `DataTable` ya trae encabezados semanticos y scroll con teclado), ux-copy (los textos del diseno; la ayuda de Ataque y Defensa explica el parentesis), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 6b950e6a

(revisor 20261223T1906Z-r6it12; los dos ejes de la receta 2 en pasada propia, a ciegas del diseno) **Veredicto: aprobar.**
Sin hallazgos.

Comprobado, no leido:

- **El numero:** un recuento en Python escrito sin mirar la consulta, sobre 40 bases al azar de 5 partidas (cinco nicks que
  cambian de equipo ronda a ronda, tu `team_index` 0 o 1, rondas sin lado o sin tu fila, partidas excluidas), con cinco
  filtros (ninguno, cada lado, mapa, operador) y minimos 1, 4 y 9: 600 de 600 iguales en `me` y en cada fila (rondas,
  ganadas, winrate, `low_sample`; el rating, dentro del redondeo a 2 decimales) y los mismos companeros, en el mismo
  orden, que `teammate_synergy`.
- **Mutaciones:** sin la condicion de equipo (6 fallos), el `*` en el borde (1), los puntos sin dividir (2).
- **Entradas raras en `/api/teammates/`** (error-handling-as-design): `side=xx`, `side=%00`, `map=%00`, `days=abc`,
  `until=foo`, `session=abc`, `min_rounds` vacio, `abc`, `0`, `-5` y de 20 digitos: todo 200; el minimo que devuelve la
  respuesta es el que se aplico (1 a 10000), y es el que cita la nota de la tabla.
- **Intencion:** los cinco criterios con su test o su e2e; nada fuera de alcance (el perfil y el CSV `teammates` no
  cambian). El rating es el tuyo, dicho en la ayuda de la columna y en `metricas.md`, que suma su fila y la de muestra minima.
- **Datos:** una ronda sin ganador cuenta como no ganada, igual que en Sinergia (`RoundPlayer.won` no admite nulo).

`verificar.sh`: VERDE 6b950e6a3 (1568 tests backend, 550 vitest, 180 e2e), con `origin/dev` ef0fb04b ya fusionado.

Skills: error-handling-as-design (de turno, skillsf99).
OMC: plan=— · revisión=0 hallazgos (pasada propia con la receta 2, sin subagente) · verificación=—

## QA 2026-12-23 sobre f5a21387d

(qa 20261223T1929Z-r6it14; pasada propia, sin subagentes) **Todo pasa: `aprobado`.**

`verificar.sh`: VERDE f5a21387d (1568 tests backend, 550 vitest, 180 e2e), con `origin/dev` ef0fb04b dentro.

Base de prueba: `migrate`, `seed_demo` y encima un script del scratchpad con `factories.py`: tus resultados al azar, 12
rondas tuyas sin lado, 40 filas de companeros pasadas al rival, una partida excluida, una partida con un solo jugador y
un segundo «Nico» con otro `profile_id`.

- **Agregado por lado (criterios 1 y 2):** recalculado a mano en Python, ronda por ronda, contra `/api/teammates/?min_rounds=1`:
  8 celdas, 0 distintas. Chamo en ataque 99 rondas, 49 ganadas, 49.5 %, rating 1.05; Seba en defensa 73, 36, 49.3 %, 0.92.
  El total es ataque + defensa + las rondas sin lado (Chamo: 180 = 99 + 71 + 10). Los dos «Nico» salen en filas separadas.
- **Filtros (3):** `curl` con base vacia y sembrada, los 22 en 200: `side=Attack` (defensa en 0), `side=Defense&min_rounds=50`,
  `until=foo`, `page=-1`, `min_rounds=` y `-3` (vuelve 1), `map=`, `operator=Ash`, `session=0`, `site=x`. Vecinos
  `/api/sessions/` y `/api/export/?table=teammates` en 200. Ningun 500 en el log.
- **Panel (4):** Chromium a 1280 y 375 px con «50+ rondas»: la tabla, la linea «Tú, con todos», `44% (34)*` y su nota al pie;
  CSV `companeros-por-lado` con los mismos textos; consola limpia.
- **`metricas.md` (5):** la fila dice lo que hace el codigo (lado de tu fila, minimo sobre el total, ronda sin lado).
- **Mutaciones:** `>=` por `>` en el corte (10 fallos), rondas sin lado fuera del total (1), ganadas sin filtrar (3).
- **Peso:** el chunk inicial no cambia por la ficha: todo entra en `Teammates`, que se carga aparte (20 KB).

Skills del repo: accessibility-review (0 Critical, 0 Major: contraste minimo 5,71:1, orden con Enter y `aria-sort`, foco visible, `h3` bajo el `h2` del panel, a 375 px la pagina no desborda y la tabla es una region enfocable con nombre), validate-data (sin division por cero: `—`; suma de puntos sobre rondas y no promedio de promedios; `n` en cada celda; 8 valores recalculados), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente)

## Para el humano

(nada)
