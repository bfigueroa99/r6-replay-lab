# 143. Quien cierra la ronda

estado: aprobado
candado: -
rama: claude/equipo-dev/143-quien-cierra-la-ronda
tipo: funcionalidad
epica: impacto
area: fullstack
prioridad: 3
fuente: ALCANCE.md K7
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_quien_cierra.py, frontend/src/cierreDeRonda.js, frontend/src/cierreDeRonda.test.js, frontend/src/components/CierreDeRonda.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/humo.spec.js, docs/metricas.md, backend/tests/test_excluir_partida.py
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261118T1211Z-cMNRUxv, arquitecto 20261221T2112Z-crmpqE6 (revalida), dev 20261222T2029Z-vpl079i, revisor 20261223T1652Z-r6it02, qa 20261223T1706Z-r6it04

## PR

## Que gana quien usa la app

En las rondas que se cierran por eliminacion, cuantas veces la ultima baja
fue tuya cuando ganan, y cuantas fuiste la ultima victima de tu equipo
cuando pierden, por lado: separa al que remata del que abre, que es lo
unico que hoy mide Duelos de apertura.

## Criterios de aceptacion

- [ ] Agregado nuevo sobre tus rondas filtradas con
      `Round.win_condition == "KilledOpponents"`: en las ganadas, la ultima
      baja del feed (`Kill` de mayor `order`, sin teamkills) y si su autor
      eres tu (`closed`); en las perdidas, si la victima de esa ultima baja
      eres tu (`last_to_fall`). `rounds`, conteo y `pct` por lado y total.
      Test con una ronda ganada que cierras, una que cierra un compañero y
      una perdida en que caes ultimo.
- [ ] Las rondas ganadas por objetivo o tiempo (o con `win_condition`
      vacio) no entran. Test.
- [ ] Una ultima baja que es teamkill o muerte sin autor deja la ronda
      fuera del conteo de cierre, no la cuenta como tuya ni ajena. Test.
- [ ] Los filtros globales aplican sobre tu fila; test con filtro de lado.
- [ ] Se ve en Duelos o en el Resumen (el arquitecto elige) como tabla chica
      por lado con el `n` de rondas a la vista y aviso si es chico; sin dato,
      una nota. e2e con `seed_demo` y consola limpia. Fila nueva en
      `docs/metricas.md`.

## Fuera de alcance

- Partirlo por operador (otro tramo).
- Usarlo en el Rating.

## Diseno

(arquitecto 20261118T1211Z-cMNRUxv, sobre dev 2611d85) Filtros duros: pasa
(`Round.win_condition`, `Round.my_team_won`, el feed `Event` con `kind`,
`order`, autor y victima, y `team_index` por ronda: todo se guarda al
importar; sin red, sin dependencias, sin POST, sin migracion ni `recompute`;
se calcula al consultar como `kill_state` y `thrown_advantage`, porque es
una lectura del feed por ronda y no una columna). Una sola forma obvia: sin
arena ni consenso.

**Regla** (va tal cual a `metricas.md`). Universo: tus filas de
`base_queryset(**filters)` (todos los filtros globales aplican, lado
incluido) cuya ronda termino por eliminacion (`round__win_condition ==
"KilledOpponents"`) y tiene ganador (`round__my_team_won` no nulo). La
*ultima baja* de la ronda es su ultimo evento de baja del feed por `order`,
de cualquier tipo (`Kill`, `Death` o `PlayerLeave`), para no premiar con el
cierre una baja que no fue la ultima. Ganada: cuenta si esa ultima baja es
un `Kill` de alguien de tu equipo (con fila en la ronda) sobre un rival (con
fila en la ronda); *la cerraste* si el autor eres tu (`_me_ids()`).
Perdida: cuenta si es un `Kill` de un rival sobre alguien de tu equipo;
*caiste ultimo* si la victima eres tu. Si la ultima baja es un teamkill, una
muerte sin autor, un `Death`, un `PlayerLeave`, o la ronda no tiene feed, la
ronda queda fuera de los dos lados de la division y se cuenta aparte
(`unknown`). Por lado de tu fila (`Attack`, `Defense`) y total:
`won_rounds`, `closed`, `closed_pct = _pct(closed, won_rounds)`,
`lost_rounds`, `last_to_fall`, `last_to_fall_pct`. Conteos sumados; una fila
sin lado cuenta en el total y no en ningun lado. Sin referencia de "1 de 5":
partidas con menos jugadores o abandonos la vuelven falsa; el numero se lee
contra tu propio historial y el de tus otras paginas.

**Numero (statistical-analysis):** proporcion sobre las rondas que cuentan
(no sobre todas las ganadas: una ronda sin dato no es "no la cerraste"), con
el `n` a la vista; muestra minima `MUESTRA_CORTE` = 30 rondas por celda: no
se oculta, se avisa. Sin umbral nuevo.

**Archivos:**
- `backend/replays/analytics/aggregates.py`, junto a `kill_state`:
  `_ULTIMA_BAJA` (`Subquery` del `id` del ultimo `Event` con `kind__in=
  (Event.KILL, Event.DEATH, metrics.PLAYER_LEAVE)` de la ronda, por
  `-order`, espejo de `_PRIMER_EVENTO`) y `closing_kills(**filters) -> dict`.
  Dos consultas mas los ids tuyos: (1) `mine.values("side",
  "round__my_team_won").annotate(n=Count("id"))` para el universo por lado
  y resultado; (2) `Event.objects.filter(Exists(mine.filter(round_id=
  OuterRef("round_id"))), id=_ULTIMA_BAJA)` con `mi_equipo=_MI_EQUIPO`,
  `eq_autor=_equipo_de("actor_id")`, `eq_victima=_equipo_de("target_id")`,
  `lado=_MI_LADO` y el resultado de la ronda, `.values(...)` de una fila por
  ronda; la clasificacion va en Python (es una regla de cinco ramas, mas
  clara que un `Case`). `unknown` = universo menos las que cuentan.
  Devuelve `{"sides": [{"side": "Attack", ...}, {"side": "Defense", ...},
  {"side": "total", ...}], "unknown": n}`, las tres filas siempre.
- `backend/replays/views.py` + `urls.py`: `GET /api/duels/closing/`
  (`views.closing_kills`, url `closing`) al lado de `duels/kill-state/`.
  Endpoint propio, como Estado al matar: `/api/duels/` ya es grande.
- `backend/tests/test_quien_cierra.py` (Django, `factories.py`, rondas 5v5
  como `test_muertes_headshot.py` con `make_event(..., kind=...)` y
  `win_condition` puesto a mano en el `Round`):
  `test_cierras_una_ganada_y_otra_la_cierra_un_companero` (dos ganadas por
  eliminacion -> `won_rounds 2`, `closed 1`, 50.0);
  `test_caes_ultimo_en_una_perdida` (dos perdidas, en una caes ultimo y en
  otra cae un compañero -> 2, 1, 50.0);
  `test_las_ganadas_por_objetivo_o_tiempo_no_entran` (tambien
  `win_condition` vacio y ronda sin ganador);
  `test_una_ultima_baja_que_es_teamkill_queda_fuera_y_suma_a_unknown`;
  `test_una_muerte_sin_autor_o_un_abandono_al_final_quedan_fuera` (`Death`
  y `PlayerLeave` despues del ultimo `Kill`);
  `test_la_ultima_baja_es_la_de_mayor_order` (tu baja primero y la de un
  compañero despues: no la cerraste);
  `test_ronda_sin_feed_suma_a_unknown`;
  `test_parte_por_lado_y_suma_el_total` (una fila sin lado solo al total);
  `test_filtro_de_lado_aplica_sobre_tu_fila`;
  `test_sin_rondas_no_rompe` (tres filas en cero, `pct` None);
  `test_consultas_constantes` (`assertNumQueries(3)` con 1 y con 6 rondas);
  `test_api_duels_closing_responde_con_filtros` (`until=foo`).
- `frontend/src/cierreDeRonda.js` + `cierreDeRonda.test.js` (vitest):
  `hayCierres(data)` (alguna fila con `won_rounds` o `lost_rounds`),
  `filasDeCierre(data)` (Ataque, Defensa, Total con `orden` y `poca` en
  `0 < n < MUESTRA_CORTE` para cada mitad) y `textoCelda(conteo, n, pct)`
  -> "12 de 30 (40%)", raya con `n` 0. Tests: sin datos; orden y
  etiquetas; aviso en 29 y no en 30; raya sin rondas.
- `frontend/src/components/CierreDeRonda.jsx`: panel "Quién cierra la
  ronda" con su `useApi('/duels/closing/', filters)`, tabla Lado / Ganadas:
  la cerraste / Perdidas: caíste último (celdas de `textoCelda`), nota de
  muestra chica, nota con `unknown` ("N rondas por eliminación no entran:
  su última baja no se puede atribuir (teamkill, muerte sin autor, abandono o
  sin feed).") y, sin datos, "Con estos filtros no hay rondas ganadas o
  perdidas por eliminación con su última baja en el feed." Hint: "En las
  rondas que terminan por eliminación, si la última baja fue tuya cuando
  ganan y si fuiste el último de tu equipo en caer cuando pierden. Separa al
  que remata del que abre, que es lo que mide Duelos de apertura." CSV
  `quien-cierra-la-ronda`. Componente aparte y no dentro de `Duelos.jsx`
  porque la 147 toca el panel de headshots de esa pagina: aca `Duelos.jsx`
  cambia en dos lineas (import y `<CierreDeRonda filters={filters} />`
  despues de `<EstadoAlMatar />`).
- `frontend/src/pages/Duelos.jsx`: esas dos lineas.
- `frontend/e2e/humo.spec.js`: test "Duelos muestra quién cierra la ronda":
  panel por heading, numeros de las tres filas contra
  `/api/duels/closing/` formateados a mano, nota de `unknown` si la API la
  trae, consola limpia. Con `seed_demo` (medido sobre la base del e2e, dev
  2611d85): 202 rondas por eliminacion; Ataque ganadas 49 que cuentan, las
  49 cerradas por ti; Defensa perdidas 52, en las 52 caes ultimo; 101 en
  `unknown` (la semilla ordena el feed como dice T7): el test afirma contra
  la API y no contra estos numeros, y no se toca `seed_demo`.
- `docs/metricas.md`: fila **Quién cierra la ronda** en la tabla de Duelos
  junto a **Estado al matar**, con la regla de arriba; y en `## Muestra
  minima` "Quién cierra la ronda | 30 rondas por celda: no se oculta, se
  avisa".

**Orden:** tests Django en rojo -> `_ULTIMA_BAJA` y `closing_kills` ->
vista/URL -> vitest -> helper -> componente y las dos lineas de Duelos ->
e2e -> `metricas.md` -> `npm run build`.

**Puede romperse:** un e2e de Duelos que cuente paneles por posicion (el
nuevo va despues de Estado al matar); `PLAYER_LEAVE` vive en
`metrics.py`: importarlo de ahi, no repetir el literal.

**Archivos ocupados:** `aggregates.py`, `views.py`, `urls.py`,
`humo.spec.js` y `metricas.md` los tocan la 138, la 139 y la 79 con
cambios aditivos en otros lugares; `Duelos.jsx` lo tocara la 147 (disenada)
en el panel de headshots, y esta solo suma dos lineas en otro bloque: no
frena.

**Verificacion manual:** en una base real, Ganadas que cuentan + Perdidas
que cuentan + `unknown` = rondas por eliminacion de *Como se cierran tus
rondas* (Tendencias) con los mismos filtros; con "Solo ataque", Defensa
queda en raya.

Skills: no aplica (lectura del feed con precedentes `kill_state` y `_PRIMER_EVENTO`).
Skills del repo: statistical-analysis (denominador = rondas que se pueden atribuir, `unknown` aparte y no como "no la cerraste", `n` a la vista, `MUESTRA_CORTE` reusado), testing-strategy (regla y API en `TestCase`, helper en vitest, panel en e2e).
OMC: plan=— · revisión=— · verificación=—

Revalidado por arquitecto 20261221T2112Z-crmpqE6 contra dev 8bbdb0c: sigue valido. `Duelos.jsx` no lo toca ninguna rama abierta; `views.py`, `urls.py` y `aggregates.py` los tocan 139, 83, 109 y 140 en funciones distintas (cambios aditivos, sin pisada). Sin freno.

## Implementacion

(dev 20261222T2029Z-vpl079i, contexto nuevo de la rotacion de loops, sobre dev 03553b9)

Quedo el diseno completo:

- `aggregates.py`: `_ULTIMA_BAJA` (espejo de `_PRIMER_EVENTO`, por `-order`, con `Kill`, `Death` y `PLAYER_LEAVE` de `metrics.py`) y `closing_kills(**filters)`, junto a `_MI_LADO` (lo usa). Tres consultas: el universo por lado y resultado, la ultima baja de cada ronda con los equipos de autor y victima y tu lado, y tus ids; la clasificacion va en Python. Devuelve `sides` (Attack, Defense, total, siempre las tres) y `unknown`.
- `views.py` + `urls.py`: `GET /api/duels/closing/` (url `closing`) junto a `duels/kill-state/`.
- `tests/test_quien_cierra.py` (12): los 12 del diseno, con `assertNumQueries(3)` con 1 y con 6 rondas y la API con `until=foo` y `side=Defense`.
- `cierreDeRonda.js` + vitest (7): `hayCierres`, `filasDeCierre` (orden, etiquetas, `poca` en 29 y no en 30, mitad vacia sin aviso) y `textoCelda` («12 de 30 (40%)», raya sin rondas).
- `components/CierreDeRonda.jsx`: panel «Quién cierra la ronda» con su `useApi`, tabla Lado / Ganadas: la cerraste / Perdidas: caíste último, aviso de muestra, nota de `unknown`, nota sin datos, CSV `quien-cierra-la-ronda`; `Duelos.jsx` suma el import y la linea despues de `<EstadoAlMatar />`.
- `humo.spec.js`: `Duelos muestra quién cierra la ronda` (las tres filas contra la API formateadas a mano, nota de `unknown` segun la API, consola limpia).
- `docs/metricas.md`: fila **Quién cierra la ronda** junto a Estado al matar y su linea en `## Muestra minima`.

Desvio: `backend/tests/test_excluir_partida.py` (fuera de `archivos:`) suma `"closing"` a `COMPARADAS`: `test_toda_ruta_esta_clasificada` exige clasificar cada ruta nueva, y esta da numeros, asi que se compara con y sin la partida excluida (pasa).

TDD: `python3 manage.py test tests.test_quien_cierra` en rojo antes del codigo (12 errores, `closing_kills` no existe), despues 12 en verde (dos arreglos del helper del test: `RoundPlayer.won` no admite nulo y la fabrica reemplaza el lado vacio); `npx vitest run src/cierreDeRonda.test.js` en rojo (`Failed to load url ./cierreDeRonda.js`), despues 7 en verde; el e2e nuevo en verde con el build.

Revision ciega (eje de estandares, `revision.md`): pasada propia del lider sobre el diff sin `docs/backlog` (este contexto no lanza subagentes): aprobar, sin hallazgos (sin tildes en identificadores, UI con tildes, sin `console.log`, numero nuevo con su fila en `metricas.md`, sin dependencias ni POST).

Verificacion: `verificar.sh` ROJO 4d70f7da (`test_toda_ruta_esta_clasificada`: `'closing'` sin clasificar), arreglado; VERDE a43992d5a en 270s (1484 tests backend, 521 vitest, 167 e2e).

Verificar en el PC: en Duelos, con la base real, Ganadas + Perdidas del Total + las rondas de la nota «no entran» = rondas por eliminacion de *Como se cierran tus rondas* (Tendencias) con los mismos filtros; con «Solo ataque», Defensa queda en raya.

Skills: no aplica (lectura del feed con precedentes `kill_state` y `_PRIMER_EVENTO`).
Skills del repo: statistical-analysis (denominador = rondas atribuibles, `unknown` aparte, `n` a la vista, `MUESTRA_CORTE`), testing-strategy (regla y API en `TestCase`, helper en vitest, panel en e2e), test-driven-development (rojo visto en Django y vitest), verification-before-completion (verde a la vista en este turno). `modern-web-guidance` y `ux-copy` no se leyeron: el panel repite el patron de `VentajaTirada` y los textos son los del diseno.
OMC: plan=— · revisión=sin hallazgos (pasada propia) · verificación=—

## Revision 2026-12-23 sobre 1e9087ae

(revisor 20261223T1652Z-r6it02; la rama con `origin/dev` 2a90e198 fusionado. Primero a ciegas sobre el
diff sin `docs/backlog`, despues contra la ficha. Pasada propia en los dos ejes: este turno no lanza
subagentes)

- [bug] [MEDIUM] frontend/src/components/CierreDeRonda.jsx:57 y docs/metricas.md (fila Quién cierra la ronda)
  Que pasa: la nota de las rondas que no entran da cuatro causas (teamkill, muerte sin autor, abandono,
  sin feed) y falta una quinta que el codigo si manda a `unknown`: la ultima baja es entre rivales, pero
  la hizo el equipo que ya habia perdido (un intercambio final, una trampa).
  Como reproducirlo: ganada con el feed `[(yo, rival0), (rival0, mate0)]` -> `unknown` 1. Con `seed_demo`
  las 101 rondas de la nota son de esa causa (66 ganadas con ultima baja rival, 35 perdidas con ultima
  baja tuya) y ninguna de las cuatro que nombra.
  Arreglo sugerido: sumar «o una baja del equipo que perdió la ronda, después de decidida» a la nota y a
  la fila de `metricas.md`. Los numeros no cambian.
- [bug] [LOW] backend/replays/analytics/aggregates.py (`_ULTIMA_BAJA`)
  Que pasa: el abandono de alguien que ya habia caido no es una baja, pero saca la ronda de la cuenta.
  Como reproducirlo: ganada con `[(yo, rival0), (rival0, "", PlayerLeave)]` -> `unknown` 1, `won_rounds` 0.
  Solo temporadas anteriores a Y9S1: `pydissect/events.py` no emite abandonos desde ahi. Se informa en la
  nota, no falsea el porcentaje.
  Arreglo sugerido: ignorar el `PlayerLeave` de quien ya tiene muerte en la ronda, o dejarlo asi.
- [bug] [LOW] frontend/src/components/CierreDeRonda.jsx:12 y :18
  Que pasa: «Descargar CSV» baja solo el porcentaje, sin el conteo ni las rondas que la pantalla muestra.
  Por que es cierto: `celdaCsv` (`ui.jsx`) usa `col.csv` o `row[col.key]`, y las dos columnas tienen
  `key` `closed_pct` / `last_to_fall_pct` y ningun `csv`: «49 de 49 (100%)» sale como `100.0`.
  Arreglo sugerido: `csv: (row) => textoCelda(...)` en las dos columnas, o columnas aparte de conteo y rondas.

Criterios: (1) y (2) `test_cierras_una_ganada_...`, `test_caes_ultimo_...`, `test_las_ganadas_por_objetivo_...`,
`test_parte_por_lado_...`; (3) `test_una_ultima_baja_que_es_teamkill_...`, `test_una_muerte_sin_autor_...`;
(4) `test_filtro_de_lado_...`; (5) e2e «Duelos muestra quién cierra la ronda» y las dos filas de `metricas.md`.
Fuera de `archivos:` no queda nada sin explicar (`test_excluir_partida.py` esta en el desvio).

Cuadre sobre `seed_demo`: 49 + 52 + 101 = 202 = 115 + 87 de *Como se cierran tus rondas*; tambien cuadra
con lado Ataque (49 + 66 = 115), operador Ash (17 + 22 = 39) y mapa Border (20 + 12 + 31 = 63). 20 ms sin filtros.
Mutaciones: 9 de 9 caen (orden, cada tipo de evento, equipo de autor y de victima, victima, universo).
Tests que suma la revision (3, en verde): intercambio final, suicidio al final y un evento que no es baja.
Aguantaron: partida excluida, `OperatorSwap` despues del ultimo `Kill`, suicidio, fila sin lado.
Puerta: `verificar.sh` VERDE 1e9087ae0 en 488s (1513 tests backend, 525 vitest, 168 e2e), salida 0.

Veredicto: aprobar. Ningun CRITICAL ni HIGH; el MEDIUM es de texto y no bloquea.

Skill de turno: cazar-bugs (clases de borde del feed, control positivo y cuadre por dos caminos; los
hallazgos quedan aca y no como `xfail`: el playbook no deja empujar tests que fallan).
Skills del repo: verification-before-completion (verde a la vista en este turno).
OMC: plan=— · revisión=3 hallazgos (0 arreglados), pasada propia · verificación=—

## QA 2026-12-23 sobre ee3e878a

(qa 20261223T1706Z-r6it04) `verificar.sh` VERDE ee3e878a8 en 540s (1513 tests backend, 525 vitest, 168 e2e), salida 0.
Sin migraciones ni `recompute`.

- (1)(3) `closing_kills` contra un recuento propio fila por fila, sin mirar la consulta: 17 combinaciones de filtros
  iguales en `seed_demo` (Ataque 49 de 49, Defensa 52 de 52, 101 fuera) y otras 17 con la base revuelta (abandonos,
  `Death`, bajas sin autor, teamkills al final, rondas sin ganador, por tiempo y una partida excluida: 7 de 11 y 9 de
  18, 74 fuera). Aparte, el mismo numero con SQL directo: `[('Attack', 1, 49), ('Defense', 0, 52)]`.
- (2) Mutacion: sin `win_condition="KilledOpponents"` cae `test_las_ganadas_por_objetivo_o_tiempo_no_entran`.
  Otras tres (orden, `unknown` en 0, fila sin lado contada en Ataque) caen tambien.
- (4) `curl` a `/api/duels/closing/`, 200 con base vacia y sembrada: `until=foo`, `page=-1`, filtros vacios,
  `side=Attack`, `side=Nada`, `session=zzz`, `days=99999999999` y `map=%00`; POST 403. Vecinos (`duels/`,
  `kill-state`, `death-state`, `thrown-advantage`, `rounds/lost-alive`) en 200.
- (5) Chromium a 1280, 390 y 320 px: filas iguales a la API, sin desborde, consola limpia. Con `operator=Ash`
  (17 rondas) sale el aviso de menos de 30; con lado Ataque, Defensa queda en raya; con la API en 500, el error del
  panel; sin rondas que cuenten, la nota.
- Peso: chunk inicial 203,9 kB en dev y 204,0 aca; Duelos 18,9 -> 20,9 kB.

Skills del repo: accessibility-review (0 Critical, 0 Major: contraste minimo 5,71:1; las cabeceras y el CSV se
alcanzan con Tab, con foco visible de 2 px, y Enter ordena con `aria-sort`), design-critique (el panel sigue a sus
vecinos; una idea a `ALCANCE.md`), validate-data (sin division por cero ni promedio de promedios, `n` en cada celda;
salvedad: la nota de las que no entran no nombra la baja del equipo que perdio, ya en la Revision),
verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (receta 3 en pasada propia, sin subagente)

## Para el humano

- Hallazgos de la revision que no bloquean: la nota de «no entran» no nombra el intercambio final (MEDIUM, texto) y un abandono de quien ya cayo saca la ronda de la cuenta (LOW, solo antes de Y9S1); el CSV del panel baja el % sin las rondas (LOW).
