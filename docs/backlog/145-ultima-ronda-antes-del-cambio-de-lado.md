# 145. La ultima ronda antes del cambio de lado

estado: aprobado
candado: release 2026-12-23T19:41Z
rama: claude/equipo-dev/145-ultima-ronda-antes-del-cambio-de-lado
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B20 (reverso de la ficha 58, primera ronda de cada mitad)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_mitades.py, frontend/src/ultimaDeMitad.js, frontend/src/ultimaDeMitad.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1646Z-r6it01, dev 20261223T1800Z-r6it09, revisor 20261223T1906Z-r6it12, qa 20261223T1928Z-r6it13

## PR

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

## Diseno

(arquitecto 20261223T1646Z-r6it01, sobre dev 2a90e19) Filtros duros: pasa (`Round.number`, `overtime_number`, `my_side`,
`my_team_won`; sin red, POST, dependencias, migracion ni `recompute`). Una forma obvia: sin arena ni consenso.

**Premisas revisadas.** (1) Hay una sola por partida: la que cierra la **primera** mitad. La segunda termina en
prorroga o en el final, no en un cambio de lado (y su ultima ronda es de match point, fuera de alcance). El titulo de
la tabla lo dice en singular. (2) El criterio 3 dice que las tablas de ronda no cuentan las rondas sin ganador; las
de Mitades si las cuentan (`totals()` usa `won`, que las toma como perdidas). Se cumple el criterio: esta tabla lleva
su `decided` y no reusa `_filas_por_tramo`; `by_half` y `by_half_opener` no se tocan.

**Regla** (va a `metricas.md`). Mismo universo que **Primera ronda de cada lado**: rondas sin prorroga, con lado, de
partidas con lado inicial. *Última antes del cambio* = la ronda numero `cambio - 1`, con `cambio` =
`_primera_tras_el_cambio`. Tiene que ser justo la anterior: si falta su `.rec`, esa partida no aporta ultima y sus
rondas van al resto (la mas alta que quedo no es la que cerro la mitad). *Resto* = tus demas rondas de ese lado. Por
lado de la ronda: `rounds`, `decided` (con ganador), `won` y `winrate` = `won / decided`. Sin cambio de lado, todo es
resto. Con el cambio en la segunda ronda, la ultima es tambien la *Ronda 1* de la tabla de al lado. Se lee de la
partida entera: el filtro de lado elige filas, no cambia cual es la ultima.

**Muestra (statistical-analysis).** Una ronda por partida: 30 «ultimas» de un lado son mas de 30 partidas, asi que el
aviso comun (`MUESTRA_CORTE` = 30 rondas por fila) sale casi siempre, y esta bien que salga. La comparacion es contra
el resto del **mismo lado**, no contra tu total, porque los dos lados tienen winrates de base distintos. Sin banda de
ruido ni color.

**Archivos:**
- `aggregates.py`, debajo de `by_half_opener`: `by_half_closer(**filters) -> list[dict]`, filas en orden fijo
  `(Attack, last), (Attack, rest), (Defense, last), (Defense, rest)`:
  `{"side", "closer": "last" | "rest", "rounds", "decided", "won", "winrate"}`, con ceros y `winrate` nulo donde no
  hay. Con `?side=` solo las dos de ese lado (como `by_overtime_side`). Consulta unica, probada en un spike: el
  `con_lado` de `by_half_opener` con `cambio` anotado, mas `ultima=Case(When(round__number=F("cambio") - 1,
  then=Value(1)), default=Value(0))`, agrupado por `round__my_side` y `ultima` (con `cambio` nulo el `When` no se
  cumple y cae en resto). El tramo comun de las dos funciones se extrae a `_rondas_con_lado_inicial(**filters)`:
  `by_half` tambien lo repite, y los tres tienen que mirar el mismo universo.
- `views.py`, `trends()`: `"by_half_closer": agg.by_half_closer(**filters)` debajo de `by_half_opener`.
- `backend/tests/test_mitades.py`, clase `UltimaDeMitadTests` (reusa `_partida`):
  `test_ocho_rondas_con_cambio_en_la_cinco_la_ultima_es_la_cuatro` (4 en ataque y 4 en defensa, solo la R4 perdida:
  Attack last 1/1/0 0.0, rest 3/3/3 100.0, Defense last 0, rest 4);
  `test_sin_cambio_de_lado_todo_es_resto`;
  `test_si_falta_la_ronda_anterior_al_cambio_no_hay_ultima` (borrar la R3 de un 3 y 3);
  `test_la_prorroga_no_entra`; `test_una_ronda_sin_ganador_no_entra_al_winrate` (`rounds` 1, `decided` 0, nulo);
  `test_arrancar_en_defensa_pone_la_ultima_en_defensa`;
  `test_el_filtro_de_lado_no_cambia_cual_es_la_ultima` (`side="Attack"` da dos filas con los mismos numeros);
  `test_el_filtro_de_mapa_aplica`; `test_base_vacia_da_cuatro_filas_en_cero`;
  `test_consultas_constantes` (`assertNumQueries(1)`); `test_trends_trae_by_half_closer`.
- `frontend/src/ultimaDeMitad.js`: `filasUltimaDeMitad(data)` -> filas con `orden`, `clave` y `tramo`: «Ataque:
  última antes del cambio», «Ataque: resto», y lo mismo con Defensa; `[]` si ninguna «last» tiene rondas. Vitest:
  orden y etiquetas, `[]` sin ultimas, una sola pareja con filtro de lado.
- `frontend/src/pages/Trends.jsx`, panel «Por mitad de la partida», justo debajo de la tabla «Primera ronda de cada
  lado» y su nota: `<h3>` «Última ronda antes del cambio de lado»; `DataTable` con Tramo, Rondas y Ganadas (`digits:
  0`, `help`: «Sobre las rondas con ganador.»), sin orden (`sortable: false`), `csvName`
  `ultima-ronda-antes-del-cambio`; la misma nota de `filasConPocaMuestra`. Sin filas: «Ninguna partida cambió de lado
  con estos filtros.».
- `frontend/e2e/humo.spec.js`: `Tendencias muestra la última ronda antes del cambio de lado`: las cuatro filas con los
  `rounds` y el `winrate` de la API (`seed_demo`: ataque 29 y 87, defensa 0 y 87; la demo alterna de lado cada ronda),
  consola limpia.
- `docs/metricas.md`: fila **Última ronda antes del cambio de lado** debajo de **Primera ronda de cada lado**, con la
  regla de arriba, y su nombre en la fila «Cortes de Tendencias» de `## Muestra minima`.

**Orden:** tests Django en rojo -> extraer `_rondas_con_lado_inicial` con los tests viejos en verde ->
`by_half_closer` -> clave en `trends()` -> vitest -> helper -> tabla -> e2e -> `metricas.md`.

**Puede romperse:** el e2e «Tendencias muestra la tabla por mitad» busca la celda `Resto` exacta y unica en ese
panel: por eso las etiquetas llevan el lado delante; una celda que diga solo «Resto» lo rompe. La 157 agrega otro
panel en `Trends.jsx`: contexto, no logica.

**Verificacion manual:** `seed_demo` + `runserver`, `/tendencias`, «Por mitad de la partida»: la tabla nueva con 29 y
87 en ataque, y `—` en la ultima de defensa (la demo arranca siempre en ataque). En el PC: en una Ranked completa, la
ultima es la R3 si el cambio fue en la R4.

Skills: no aplica (corte de Tendencias con precedente `by_half_opener`).
Skills del repo: statistical-analysis (referencia = resto del mismo lado, denominador = rondas con ganador, una por partida, aviso con 30), testing-strategy (regla y bordes en `TestCase`, etiquetas en vitest, tabla en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T1800Z-r6it09) El diseno completo: `_rondas_con_lado_inicial` (lo
usan `by_half`, `by_half_opener` y la nueva), `by_half_closer`, la clave en
`/api/trends/`, `ultimaDeMitad.js`, la tabla en «Por mitad de la partida», el e2e
y `metricas.md`. Sin migracion ni `recompute`.

**Criterio -> test** (`UltimaDeMitadTests` salvo aviso):
- Por lado, ultima y resto, con cambio en la R5:
  `test_ocho_rondas_con_cambio_en_la_cinco_la_ultima_es_la_cuatro`; nunca una de
  prorroga: `test_la_prorroga_no_entra` y
  `test_un_cambio_de_lado_en_prorroga_no_hace_ultima` (agregado).
- Sin cambio de lado: `test_sin_cambio_de_lado_todo_es_resto`; falta la anterior:
  `test_si_falta_la_ronda_anterior_al_cambio_no_hay_ultima`.
- Sin ganador: `test_una_ronda_sin_ganador_no_entra_al_winrate`.
- Filtros: `test_el_filtro_de_mapa_aplica` y
  `test_el_filtro_de_lado_no_cambia_cual_es_la_ultima` (los dos lados).
- Tendencias: e2e `Tendencias muestra la última ronda antes del cambio de lado`,
  con los numeros de la API y consola limpia. El aviso de muestra chica no lo
  afirma ese test: usa `filasConPocaMuestra`, que ya tiene los suyos.

**Desvios:**
- Sin filas, la nota dice «Ninguna última ronda antes del cambio de lado con estos
  filtros.» y no «Ninguna partida cambió de lado…»: con el filtro en Defensa hay
  partidas que cambiaron de lado, y la frase del diseno seria falsa. El e2e fija
  ese caso con `?side=Defense`.
- `metricas.md` dice ademas que las tablas de mitades, prorroga por lado y primera
  ronda toman una ronda sin ganador como perdida, para que nadie compare los dos
  porcentajes sin saberlo. Esas tablas no se tocaron.

**Comprobado aparte:** un recuento en Python, partida por partida y sin mirar la
consulta, da lo mismo sobre `seed_demo` revuelto (lado inicial y momento del cambio
al azar, rondas sin lado, sin ganador, borradas, de prorroga y una partida
excluida), sin filtro y con cada lado. Cinco mutaciones, cada una con al menos un
test en rojo: `cambio` y `cambio - 2` en vez de `cambio - 1`, todas las anteriores
al cambio, dividir por `rounds`, y contar la prorroga al buscar el cambio.

`verificar.sh`: VERDE ea3783dbb (1542 tests backend, 531 vitest, 170 e2e), sobre
`origin/dev` aa188215.

Skills: no aplica (el diseno ya lo resolvio con un precedente del repo).
Skills del repo: test-driven-development (rojo visto: 12 errores por `by_half_closer` inexistente, y vitest sin `ultimaDeMitad.js`), modern-web-guidance (`responsive-table` salio en la busqueda; no se aplico nada: `DataTable` ya trae encabezados y scroll), ux-copy (nota vacia que dice que falta y que depende de los filtros), verification-before-completion (salida de `verificar.sh`).
Skill de turno (skillsf99): react-patterns: filas derivadas en el render por una funcion pura, sin estado, efecto ni memo; clave estable por lado y tramo.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 61ef8eaf

(revisor 20261223T1906Z-r6it12; a ciegas con `revision.md`, en pasada propia) **Veredicto: aprobar.** Sin hallazgos.

Comprobado, no leido:

- **La regla:** un recuento en Python escrito sin mirar la consulta, sobre 60 bases al azar de 6 partidas (rondas que
  faltan, sin lado, sin ganador, sin tu fila, de prorroga con lado al azar, partidas excluidas, mitades de 0 a 6 rondas),
  con cinco filtros (ninguno, cada lado, mapa, operador): 300 de 300 iguales en `rounds`, `decided` y `won`.
- **Lo que se movio:** `by_half` y `by_half_opener` quedan con la misma consulta tras extraer `_rondas_con_lado_inicial`;
  sus tests no se tocaron y siguen en verde.
- **Mutaciones:** `cambio` en vez de `cambio - 1` (8 tests de la rama en rojo), dividir por `rounds` (1), devolver
  siempre los dos lados (2), contar perdidas como ganadas (1).
- **Entradas raras en `/api/trends/`** (error-handling-as-design): `side=xx`, `side=attack`, `side=%00`, `map=%00`,
  `days=abc`, `days=99999999999`, `until=foo`, `session=abc`, `operator=x`: todo 200. Un filtro que no calza da filas en
  cero con `winrate` nulo, nunca un 0 % inventado, y la pagina muestra la nota.
- **Criterios:** los cinco con su test o su e2e. El aviso de muestra chica solo lo cubre `filasConPocaMuestra` en
  vitest, como en las tablas vecinas. Archivos: los de `archivos:`. `metricas.md`: fila propia y fila de muestra minima.

`verificar.sh`: VERDE 61ef8eaf6 (1567 tests backend, 546 vitest, 180 e2e), con `origin/dev` 157 ya fusionado.

Skills: error-handling-as-design (de turno, skillsf99).
OMC: plan=— · revisión=0 hallazgos (pasada propia con la receta 2, sin subagente) · verificación=—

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
