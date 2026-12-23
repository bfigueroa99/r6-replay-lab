# 141. Compañeros que pierden vivos

estado: aprobado
candado: -
rama: claude/equipo-dev/141-companeros-que-pierden-vivos
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C20 (el reverso de la 131, `won_without_me`, que ya cuenta quien seguia vivo en las rondas que el equipo gano sin ti)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_vivo_en_perdidas.py, frontend/src/vivoEnPerdidas.js, frontend/src/vivoEnPerdidas.test.js, frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261114T0316Z-cwWsU9i, arquitecto 20261221T2112Z-crmpqE6 (revalida), dev 20261223T1652Z-r6it03, revisor 20261223T1706Z-r6it04, qa 20261223T1717Z-r6it05, dev 20261223T1748Z-r6it08, revisor 20261223T1800Z-r6it09, qa 20261223T1803Z-r6it10

## PR

## Que gana quien usa la app

En Compañeros, por compañero habitual, cuantas de las rondas que tu equipo
perdio jugando con el terminaron con el vivo: quien se guarda cuando la ronda
se va. Hoy la app cuenta quien sigue vivo en las que ganaste sin ti (131),
pero no en las perdidas.

## Criterios de aceptacion

- [x] Agregado nuevo: por compañero habitual (el mismo criterio de
      habitual que `won_without_me`), sobre tus rondas filtradas que tu
      equipo perdio (`Round.my_team_won=False`; sin ganador no cuenta) y en
      que el estaba en tu equipo: `lost_rounds`, `alive_at_end` (su
      `RoundPlayer.survived`) y `pct`. Test con un compañero vivo en 2 de 3
      perdidas y una ronda ganada que no entra.
- [x] Al lado, la misma tasa tuya en esas rondas (tu `survived`), para
      comparar. Test.
- [x] Un jugador que en otra ronda fue rival no suma en esa ronda (se lee
      `team_index` ronda por ronda). Test.
- [x] Los filtros globales aplican sobre tu fila de la ronda; test con
      filtro de lado.
- [x] Panel o columna en Compañeros, junto a "Ganadas sin ti", con el `n`
      (perdidas juntos) a la vista y aviso de muestra chica; sin filas, una
      nota. e2e con `seed_demo`, numeros de la API y consola limpia. Fila
      nueva en `docs/metricas.md`.

## Fuera de alcance

- Marcar esas rondas en el detalle de partida (otro tramo, como F27).
- Distinguir "vivo y escondido" de "vivo peleando": el `.rec` no trae
  posicion ni dano.

## Diseno

(arquitecto 20261114T0316Z-cwWsU9i) Filtros duros: pasa. Usa `RoundPlayer.survived`,
`team_index` y `Round.my_team_won`, que el import ya escribe para cada jugador
de la ronda; sin red, sin dependencias, sin POST, sin migracion ni
`recompute`; se calcula al consultar como `won_without_me`. No es premisa
falsa: Compañeros solo cuenta quien sigue vivo en las ganadas sin ti (131), y
la 139 (`disenado`) mide **tu** supervivencia en las perdidas por lado y mapa
en Tendencias, no la de cada compañero. Una sola forma obvia (el espejo de
*Quién la sostiene*): sin arena ni consenso.

**Regla** (va tal cual a `metricas.md`). Universo: tus rondas filtradas que
tu equipo perdio, `perdidas = base_queryset(**filters).filter(round__my_team_won=False)`
(`False` deja afuera las sin ganador). *Tú*: de `perdidas`, en cuantas tu fila
tiene `survived=True`. Por compañero habitual (la regla de `won_without_me`:
5 partidas en tu equipo, todo el historial, por `Player`): sus filas con
`is_me=False` en esas rondas y con tu `team_index` (en una ronda en que fue
rival no suma); `lost_rounds` = esas filas, `alive_at_end` = las de
`survived=True`, `pct = _pct(alive_at_end, lost_rounds)`, y al lado
`me_alive` = en cuantas de **esas mismas** rondas terminaste vivo tu y
`me_pct = _pct(me_alive, lost_rounds)`: la comparacion es pareada, ronda por
ronda, y no contra tu promedio general. Conteos sumados, nunca promedio de
partidas. Muestra minima: 10 rondas perdidas juntos (`VIVO_EN_PERDIDAS_MIN`):
no se oculta, se marca con `*`.

Por que 10 y no el 5 de `GANADA_SIN_TI_MIN` (statistical-analysis): aca se
comparan dos proporciones sobre el mismo `n`, y con menos de 10 rondas una
sola ronda mueve cada % 10 puntos o mas, asi que la diferencia entre el y vos
es ruido; ademas un habitual (5 partidas) suele sumar decenas de perdidas
juntos (en `seed_demo`, 42 a 87), asi que con 5 la marca no saldria nunca.
Constante propia, no la de la 131: miden `n` distintos (ganadas sin ti contra
perdidas juntos). No hace falta calibrarlo con la base real.

**Archivos:**
- `backend/replays/analytics/aggregates.py`: `VIVO_EN_PERDIDAS_MIN = 10`
  (comentario con el porque de arriba) y `alive_in_losses(**filters) -> dict`
  justo despues de `won_without_me` (antes de `clutch_detail`). Consultas:
  1) `yo = perdidas.aggregate(lost_rounds=Count("id"), alive_at_end=Count("id", filter=Q(survived=True)))`;
  2) `habituales` copiada de `won_without_me` (misma razon que su comentario:
  la 79 toca esa consulta y un helper chocaria);
  `mia_perdida = perdidas.filter(round_id=OuterRef("round_id"), team_index=OuterRef("team_index"))`
  y `mia_viva = mia_perdida.filter(survived=True)`;
  `RoundPlayer.objects.filter(is_me=False, player_id__in=habituales).filter(Exists(mia_perdida))
  .values("player_id", "player__username").annotate(lost_rounds=Count("id"),
  alive_at_end=Count("id", filter=Q(survived=True)), me_alive=Count("id", filter=Exists(mia_viva)))
  .order_by("-alive_at_end", "-lost_rounds", "player__username")`
  (probado en el scratchpad sobre `seed_demo`: `Count(filter=Exists(...))`
  anda en Django 5.2). Dos consultas en total, constantes. Salida:
  `{"min_rounds": VIVO_EN_PERDIDAS_MIN, "me": {"lost_rounds", "alive_at_end", "pct"},
  "mates": [{"player_id", "username", "lost_rounds", "alive_at_end", "pct",
  "me_alive", "me_pct", "low_sample"}]}`, `low_sample = lost_rounds < VIVO_EN_PERDIDAS_MIN`.
- `backend/replays/views.py`, `teammates()`: clave `"alive_in_losses"` debajo
  de `"won_without_me"`. Sin URL nueva.
- `backend/tests/test_vivo_en_perdidas.py` (Django, `TestCase`, con los
  helpers `partidas_juntas` y `ronda` de `test_ganadas_sin_ti.py` copiados o
  importados de ahi): `test_cuenta_las_perdidas_en_que_el_companero_termino_vivo`
  (vivo en 2 de 3 perdidas -> 3, 2, 66.7; una ganada con el vivo no entra);
  `test_una_ronda_sin_ganador_no_cuenta`;
  `test_tu_tasa_en_las_mismas_rondas` (`me_alive`/`me_pct` por fila: vivo en
  1 de esas 3 -> 1, 33.3);
  `test_tu_tasa_sobre_todas_tus_perdidas` (`me` cuenta tambien perdidas sin
  habituales);
  `test_un_habitual_que_juega_de_rival_no_suma_esa_ronda`;
  `test_un_companero_no_habitual_no_sale` (4 partidas juntas);
  `test_el_filtro_de_lado_va_sobre_tu_fila`;
  `test_marca_muestra_chica_debajo_de_diez_rondas` (9 -> `low_sample`, 10 -> no);
  `test_sin_perdidas_devuelve_ceros_y_sin_filas` (`me` en 0 y `pct` None,
  `mates` vacio);
  `test_consultas_constantes` (`assertNumQueries(2)` con 1 y con 3 habituales);
  `test_teammates_devuelve_vivo_en_perdidas` (`/api/teammates/?side=...`, 200 y la clave).
- `frontend/src/vivoEnPerdidas.js` (nuevo): `filasVivoEnPerdidas(data)` ->
  filas `{clave, playerId, nombre, lost_rounds, alive_at_end, pct, me_pct,
  low_sample, orden}` (calcado de `filasSostienen` de `ganadasSinTi.js`), y
  `textoTuyo(me)` -> "Terminaste vivo en 12 de tus 87 rondas perdidas (14%)."
  (`null` sin perdidas; "1 ronda perdida" en singular).
- `frontend/src/vivoEnPerdidas.test.js` (vitest): orden y forma de las filas;
  `[]` sin datos; `textoTuyo` con 0 (null), 1 (singular) y n (plural, con el %).
- `frontend/src/pages/Teammates.jsx`: Panel "Quién sigue vivo en las
  perdidas" justo debajo de "Rondas que tu equipo ganó sin ti" y antes de
  "Teamkills". `hint`: "Rondas que tu equipo perdió con un compañero habitual
  (5 partidas o más en tu equipo) y en cuántas terminó vivo, al lado de cuántas
  de esas mismas terminaste vivo tú. Seguir vivo no dice si se guardó o si
  peleó: el replay no trae posición ni daño. Las rondas sin ganador no
  cuentan." Arriba de la tabla, `<p className="note">` con `textoTuyo`. Tabla
  con columnas Compañero (enlace a `/jugadores/<id>`, como *Quién la
  sostiene*), "Perdidas juntos" (`help`: "Rondas que tu equipo perdió con este
  compañero en tu equipo."), "Seguía vivo", "%" con la marca `*` y su `title`
  ("Menos de 10 rondas"; `help`: "Un * marca menos de 10 rondas: con tan poca
  muestra el % todavía no dice mucho."), y "Tú, en esas" (`me_pct`; `help`:
  "En esas mismas rondas, en qué % terminaste vivo tú."). `csvName`
  `vivos-en-las-perdidas`. Sin perdidas: "Sin rondas perdidas con estos
  filtros." (y sin tabla); con perdidas y sin habituales: "Ningún compañero
  habitual en esas rondas.".
- `frontend/e2e/humo.spec.js`: test "Compañeros muestra quién sigue vivo en
  las perdidas", al lado del de *ganó sin ti*: panel por su heading, con los
  numeros de `/api/teammates/` (`alive_in_losses`) y no a mano: la nota con
  `me.alive_at_end` y `me.lost_rounds`, la primera fila con nombre,
  `lost_rounds` y `alive_at_end`, enlace a `/jugadores/`; consola limpia. En
  `seed_demo` hoy: tu 12 de 87 (14%); Chamo 29 de 87 y Seba 29 de 87 (tu 12
  en esas), Nico 14 de 42 (tu 6).
- `docs/metricas.md`: fila **Quién sigue vivo en las perdidas** debajo de
  **Rondas que tu equipo ganó sin ti**, con la regla de arriba, y en
  `## Muestra minima`: "Quién sigue vivo en las perdidas | 10 rondas perdidas
  juntos por compañero (`VIVO_EN_PERDIDAS_MIN`): no se oculta, se avisa con *".

**Orden:** tests Django en rojo -> `alive_in_losses` -> clave en `teammates` ->
vitest en rojo -> `vivoEnPerdidas.js` -> panel -> e2e -> `metricas.md` ->
`npm run build`.

**Puede romperse:** `.values()` antes del `.annotate()`: el `GROUP BY` tiene
que ser solo `player_id` y `player__username` (mirar el SQL una vez). Un
compañero con dos filas en la misma ronda (dato raro) contaria dos veces,
como en `won_without_me`. El e2e de *ganó sin ti* busca filas por
`getByRole('row', { name: /^Seba 98 38/ })` dentro de su propio panel: el
panel nuevo va aparte y no lo toca.

**Archivos ocupados:** ninguna rama abierta toca `Teammates.jsx`. En
`aggregates.py`, `views.py`, `humo.spec.js` y `metricas.md` la funcion, la
clave, el test y la fila son nuevos y caen en otra zona que las de la 134, la
136 y la 137 (Duelos y el detalle de partida): sin pisada real, no se frena.
La 79 (`entregado`, espera al humano) pasa `habituales` y la raiz de tus
filas a `rondas_contables()`, y su test AST de `aggregates.py` lo exige: la
que mergee segundo pasa tambien la copia de esta ficha (como `won_without_me`,
que ya esta en dev con la misma copia).

**Verificacion manual:** `seed_demo`, `/companeros`: el panel debajo de
*Rondas que tu equipo ganó sin ti*; Chamo y Seba con 29 de 87, Nico con 14 de
42 y "Terminaste vivo en 12 de tus 87 rondas perdidas (14%)". En el seed
todas tus perdidas son de defensa: con lado Defensa salen los mismos
numeros, y con Ataque, "Sin rondas perdidas con estos filtros." y sin tabla.

Skills: no aplica (conteo sobre filas con precedente `won_without_me`; ni tabla nueva ni migracion).
Skills del repo: statistical-analysis (proporcion con su `n` a la vista, comparacion pareada en las mismas rondas y no contra el promedio general, corte de 10 con el porque, conteos sumados), testing-strategy (regla y API en Django `TestCase`, textos en vitest, panel en e2e con numeros de la API), dataviz no aplica (tabla, sin grafico).
OMC: plan=— · revisión=— · verificación=—

Revalidado por arquitecto 20261221T2112Z-crmpqE6 contra dev 8bbdb0c (con la 136 en dev): sigue valido. Ajuste: `Teammates.jsx` y el bloque de Compañeros de `humo.spec.js` los toca la 109 (rama abierta, panel Quién te venga debajo de Sinergia), y `aggregates.teammate_synergy` tambien. Implementar despues de que #109 se mergee: el panel nuevo va debajo del de la 109, y `teammate_synergy` ya trae `avenged`.

## Implementacion

(dev 20261223T1652Z-r6it03) El diseno completo: `alive_in_losses` y
`VIVO_EN_PERDIDAS_MIN` en `aggregates.py`, la clave `alive_in_losses` en
`/api/teammates/`, `vivoEnPerdidas.js`, el panel *Quién sigue vivo en las
perdidas* entre *Rondas que tu equipo ganó sin ti* y *Teamkills*, el e2e y las
dos filas de `metricas.md`. Sin migracion ni `recompute`.

**Criterio -> test** (`test_vivo_en_perdidas.py` salvo aviso):
- 2 de 3 perdidas, la ganada no entra:
  `test_cuenta_las_perdidas_en_que_el_companero_termino_vivo`; sin ganador:
  `test_una_ronda_sin_ganador_no_cuenta`.
- Tu tasa en esas rondas: `test_tu_tasa_en_las_mismas_rondas` (con un segundo
  companero que jugo solo una, para fijar que es pareada) y
  `test_tu_tasa_sobre_todas_tus_perdidas`.
- Rival en otra ronda: `test_un_habitual_que_juega_de_rival_no_suma_esa_ronda`.
- Filtros: `test_el_filtro_de_lado_va_sobre_tu_fila`.
- Panel: e2e "Compañeros muestra quién sigue vivo en las perdidas" (numeros de
  la API, enlace, consola limpia y, con Ataque, la nota sin tabla). La marca de
  muestra chica no se ve en el seed (minimo 42 perdidas juntos): la cubre
  `test_marca_muestra_chica_debajo_de_diez_rondas` en la API, no el e2e.

**Desvios:** la nota con una sola perdida dice "Terminaste vivo en 1 de 1 ronda
perdida (100%)."; se agrego un test del orden de las filas. En `metricas.md` se
dice ademas que quien se fue (`PLAYER_LEAVE`) figura no vivo (era al reves:
corregido en *Arreglo del hallazgo 1*).

**Comprobado aparte:** en `seed_demo`, 12 de 87 tuyas; Chamo y Seba 29 de 87,
Nico 14 de 42, como decia el diseno. Un recuento fila por fila en Python da lo
mismo que la consulta sin filtros y con lado, mapa y tipo de partida. El
`GROUP BY` es solo jugador y nick. Cuatro mutaciones (sin `team_index`, sin
`survived` tuyo, sin exigir derrota, minimo de habitual en 4): cada una deja al
menos un test en rojo.

`verificar.sh`: VERDE 3cdd8f05b (1510 tests backend, 523 vitest, 168 e2e).

Skills: no aplica (el diseno ya lo resolvio con un precedente del repo).
Skills del repo: test-driven-development (rojo visto antes del codigo: `manage.py test tests.test_vivo_en_perdidas` con 12 errores por `alive_in_losses` inexistente, y vitest sin `vivoEnPerdidas.js`), modern-web-guidance (`responsive-table`: sin cambios, `DataTable` ya trae encabezados semanticos y scroll), ux-copy (nota y vacios con los terminos de los paneles vecinos), sql-queries (sin cambios: sigue a `won_without_me`; `assertNumQueries(2)`), verification-before-completion (salida de `verificar.sh`).
Skill de turno (skillsf99): cazar-bugs, para mirar el diff: bordes (vacio, una ronda, 9 y 10), rival y companero, consistencia por dos caminos; sin defectos.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

### Arreglo del hallazgo 1 (2026-12-23, dev 20261223T1748Z-r6it08)

Causa: `stats.player_round_stats` marca `died` solo con un `Kill` que tiene al
jugador de victima o un `Death` suyo, y `analyse_round` deriva `survived` de
ahi; el `PLAYER_LEAVE` solo lo miran el clutch y el 1vX. La frase se copio de
la fila de la 139 sin comprobarla.

- `metricas.md`: la fila dice que quien se fue sin caer figura vivo, a que
  columnas suma, que el 1vX y el clutch hacen lo contrario, y que desde Y9S1
  el `.rec` no trae el abandono (`events.py` corta antes de leer el mensaje).
- Test `test_quien_se_fue_sin_caer_figura_vivo`: pasa por el parser y por
  `analyse_round`, con un `Death` en la misma ronda como contraste. Pasa con el
  codigo de hoy, porque el error era del texto; si el parser contara el
  abandono como muerte, falla (mutacion probada y deshecha).
- Agregado por este turno: la ayuda del panel tambien lo dice («no dice si se
  guardó, si peleó o si se fue de la partida»), en menos palabras que antes.
- Ningun numero cambia: sin tocar el parser, la consulta ni la API.
- Fuera de esta rama: la misma frase en *Rondas perdidas sobreviviendo* es la
  ficha 162. Su tercer criterio (un test con las dos reglas) queda casi
  cubierto por el de aca: el suyo puede apoyarse en este.

`verificar.sh`: VERDE 69b9ce496 (1526 tests backend, 530 vitest, 169 e2e), con
`origin/dev` d4be7f91 fusionado; dev avanzo despues a aa188215, sin conflicto.

Skills: no aplica (la causa estaba en el repo).
Skills del repo: verification-before-completion (salida de `verificar.sh` de este turno).
Skill de turno (skillsf99): ux-copy, sobre la ayuda del panel: claro y conciso (la comparacion entera en una frase), mismos terminos que las columnas. Titulo, columnas y vacios quedan igual.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 5310d2e5

(revisor 20261223T1706Z-r6it04) Primero el diff con `revision.md`, pasada
propia sin subagente; la ficha se leyo antes de terminar las pruebas de abajo,
asi que la parte ciega es solo la lectura del diff.

Sin hallazgos.

**Criterios:** los cinco tienen su test y el test falla si se rompe el codigo.
- Recuento aparte, fila por fila en Python y sin mirar la consulta, contra
  `alive_in_losses`: 17 combinaciones (sin filtro, lado, operador, sitio, tipo
  de partida) iguales en `seed_demo` (12 de 87; Chamo y Seba 29 de 87, Nico 14
  de 42) y tambien con la base revuelta: una partida excluida, supervivencias
  al azar, rondas sin ganador y Seba de rival en parte de las rondas.
- Seis mutaciones nuevas, cada una con al menos un test en rojo: contar las
  rondas sin ganador, `<=` en el corte de 10, tu supervivencia sin parear por
  ronda, habitual con los filtros puestos, orden sin `alive_at_end` y `me_pct`
  sobre tu promedio general.
- Panel en Chromium con solo 7 perdidas (lo que el seed no muestra): el `*`
  sale en las tres filas, el CSV baja con los mismos numeros, sin desborde a
  1280 ni a 375 px y consola limpia.
- `PLAYER_LEAVE` figura no vivo, como dice `metricas.md`: `pydissect/stats.py`
  lo marca `died` y `metrics.py` deriva `survived` de ahi.
- El diff no sale de `archivos:`; las dos filas de `metricas.md` estan; UI con
  tildes, codigo sin tildes; sin `print` ni `console.log`.

`verificar.sh`: VERDE 5310d2e51 (1510 tests backend, 523 vitest, 168 e2e); la
rama contiene todo `origin/dev` (2a90e198).

Skill de turno (skillsf99): statistical-analysis, sobre el numero nuevo: el `n`
va al lado del %, la comparacion es pareada en las mismas rondas, se suman
conteos y no promedios, y el texto no afirma causa ni que la diferencia sea
significativa. Sin cambios.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

Veredicto: aprobar

## QA 2026-12-23 sobre ed7ba0de

(qa 20261223T1717Z-r6it05) **Veredicto: con hallazgos** (corrige el
`aprobado` de ce5af2b2, que puse sin haber comprobado esta frase; la corrigio antes el
revisor 20261223T1706Z-r6it04 en el espejo de `backlog`).

**Hallazgo 1 (MEDIUM, `docs/metricas.md`, fila *Quién sigue vivo en las perdidas*):** dice
«Quien se fue de la partida (`PLAYER_LEAVE`) figura no vivo, como en el resto de la app», y
es al reves: figura **vivo** y suma a *Seguía vivo* y a *Tú, en esas*. Solo `Kill` y `Death`
marcan `died` (`pydissect/stats.py`, `metrics.analyse_round`). Repro: `analyse_round` sobre
`round_data(ganamos=False, rivales=3)` de `tests/test_clutch.py`, con `matchFeedback` en un
unico `PlayerLeave` de `a1` y sin `died`: `a1 {'died': False, 'survived': True}`. Lo mismo
afirman *Implementacion* y *Revision*. Para el Dev: corregir la frase (el numero no cambia:
`survived` es la columna que ya usan la 131 y la 139) y, si se quiere fijar, un test con esa
ronda. El resto de los criterios paso:

Bases propias en el scratchpad (vacia, `seed_demo` y
una armada con `factories.py`: 7 perdidas con dos habituales, uno con nick de 32
letras, una de rival, una sin ganador, una sin companeros y una partida sin
rondas), `runserver` en el 8101.

- [x] **Agregado:** `curl /api/teammates/` en el seed: Chamo y Seba 87 / 29 / 33.3,
      Nico 42 / 14 / 33.3. Recuento propio fila por fila en Python contra la API,
      en las tres bases y sin filtro, Defensa y Ataque: 9 de 9 iguales. A mano:
      29/87 = 33.3 % y 3/7 = 42.9 %.
- [x] **Tu tasa:** 12 de 87 = 13.8 % arriba; pareada con Nico, 6 de 42 = 14.3 %.
- [x] **Rival:** en la base de factories Seba jugo 8 perdidas, una de rival: figura
      con 7 y 3 vivo.
- [x] **Filtros:** Defensa 4 / 2 / 1 y Ataque 3 / 1 / 1 suman las 7 de Seba. Con
      `until=foo`, `days=-1`, `days=99999999999`, `side=xx`, `map=noexiste`, filtros
      vacios, `min_rounds=abc` y `operator=%00`: todo 200, sin traceback; vecinos
      (`matches/?page=-1`, `duels/`, `overview/`, `matches/99999/` 404) igual.
- [ ] **Panel y fila de `metricas.md`:** la fila tiene el error del hallazgo 1. El panel, en Chromium a 1280, 640 y 375 px: numeros de la API, `*` con 7
      rondas, sin desborde de la pagina y consola limpia.

**Mutacion** (codigo restaurado despues): contar las ganadas, 11 tests en rojo;
contar los muertos como vivos, 4; el singular de la nota, 1 de vitest. Quitar
`is_me=False` de la consulta de filas no hace caer nada: es equivalente, porque
`habituales` ya lo exige y tu jugador no entra ahi.

**Accesibilidad:** 0 Critical, 0 Major. Tab recorre CSV, los cinco encabezados
(botones) y los enlaces, con contorno de 2 px; a 375 px la tabla es una region con
nombre que se desplaza con teclado. Contraste: textos 5.71:1, celdas y `*` 14.17:1.
Lo que ya estaba (primera columna sin encabezado de fila) es la idea T10.

**Datos:** % `None` sin perdidas y no 0; conteos sumados; `n` a la vista; redondeo
igual en la nota y en la tabla. Chunk inicial 203.89 kB, igual que antes de la ficha.
Sin migracion, parser, Electron ni `.ps1`: nada que verificar en el PC.

`verificar.sh`: VERDE ed7ba0de3 (1510 tests backend, 523 vitest, 168 e2e).

Skill de turno (skillsf99): data-visualization. La tabla es la forma correcta con
pocos companeros y dos % pareados, y el `*` no depende del color; que la diferencia
contigo haya que restarla de cabeza, y que en el telefono los dos % queden fuera de
la vista, va como idea C22 a `ALCANCE.md`.
Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (una idea, C22), validate-data (numeros bien, definicion mal: hallazgo 1; 29/87, 3/7, 12/87 y 6/42 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=FAIL (pasada propia con la receta 3, sin subagente: 4 criterios VERIFIED, el quinto cae por la frase de `metricas.md`)

## Revision 2026-12-23 sobre 547a6e94

(revisor 20261223T1800Z-r6it09) Segunda pasada, tras el arreglo del hallazgo 1.
Primero el diff entero con `revision.md`, pasada propia sin subagente; la ficha
se leyo despues.

Sin hallazgos.

- **Hallazgo 1, cerrado:** la fila de `metricas.md` coincide con el codigo.
  `stats.player_round_stats` y `analyse_round` solo marcan la muerte con `Kill` o
  `Death`; el 1vX y los intentos de clutch si restan a quien se fue; `events.py`
  corta en Y9S1 antes de leer el mensaje de abandono. La linea «`PLAYER_LEAVE`
  figura no vivo» de la Revision anterior es falsa y queda reemplazada por esta.
- **El test nuevo prueba lo que dice:** con `PLAYER_LEAVE` contado como muerte en
  `stats.py`, `test_quien_se_fue_sin_caer_figura_vivo` cae.
- **Otras tres mutaciones, todas en rojo:** habituales sin `rondas_contables()`
  (la guardia de `test_excluir_partida.py`), `perdidas` sin `base_queryset`
  (3 tests) y la fila propia sin `team_index` (el de rival).
- **Recuento aparte en Python** contra `alive_in_losses`: `seed_demo` (12 de 87) y
  la misma base revuelta (una partida excluida, supervivencias al azar, companeros
  pasados a rival: 28 de 84, 6 habituales). Iguales sin filtro y con Defensa. Con
  Ataque, un mapa y un operador tambien, pero ahi el seed no tiene perdidas: solo
  prueban el cero.
- **Criterios:** los cinco tienen test. El diff no sale de `archivos:`; UI con
  tildes, codigo sin tildes; sin `print` ni `console.log`; filas de `metricas.md`
  presentes.

`verificar.sh`: VERDE 547a6e94a (1543 tests backend, 533 vitest, 170 e2e), con
`origin/dev` fusionado sin conflicto (entro la 147).

Skill de turno (skillsf99): react-patterns, sobre el panel: las filas y la nota se
derivan en el render, sin estado ni efecto; la clave de fila es el id del jugador;
sin memo de mas; enlaces y encabezados semanticos. Sin cambios.
Skills del repo: verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

Veredicto: aprobar

## QA 2026-12-23 sobre 23269db9

(qa 20261223T1803Z-r6it10) **Veredicto: aprobado.** El hallazgo 1 de la QA anterior esta cerrado.

`verificar.sh`: VERDE 23269db9d (1543 tests backend, 533 vitest, 170 e2e), con `origin/dev` aa188215 dentro.

Bases propias en el scratchpad: vacia, `seed_demo` y `seed_demo` revuelta (supervivencia al azar, 20 rondas sin
ganador, 126 perdidas de los dos lados, Seba pasado a rival en parte de las rondas, una partida excluida). `runserver` en el 8102.

- [x] **Agregado:** recuento propio en Python, ronda por ronda y sin la consulta, contra `curl /api/teammates/`: 3 de 3
      casos iguales en la vacia, 7 de 7 en el seed y 7 de 7 en la revuelta (sin filtro, por lado y por operador).
      Seed: Chamo y Seba 29 de 87 = 33.3 %, Nico 14 de 42. Revuelta: Chamo 50 de 121 = 41.3 %, Seba 33 de 98 = 33.7 %.
- [x] **Tu tasa, pareada:** revuelta, 36 de 121 = 29.8 % en total, y 29 de 98 = 29.6 % en las de Seba.
- [x] **Rival:** el recuento salta las rondas de Seba en el otro equipo; coincide (98 y no 121).
- [x] **Filtros:** revuelta, Ataque 48 + Defensa 73 = 121. Con `until=foo`, `days=-1`, `days=99999999999`, `side=xx`,
      `map=noexiste`, filtros vacios, `min_rounds=abc` y `operator=%00`: 200, sin traceback; vecinos igual.
- [x] **Panel y `metricas.md`:** Chromium a 1280, 640 y 375 px con `?operator=Ash` de la revuelta: numeros de la API, `*`
      solo en Nico (8 rondas), CSV con los mismos valores, sin desborde de la pagina y consola limpia. La fila de
      `metricas.md` ya dice que quien se fue figura vivo, y lo fija `test_quien_se_fue_sin_caer_figura_vivo`.

**Mutacion** (codigo restaurado despues): tu supervivencia sin parear, 1 test en rojo; contar las rondas sin ganador, 1.
Exigir mas de 5 partidas en vez de 5 **no hacia caer nada**: se agrego `test_con_cinco_partidas_justas_ya_es_habitual`,
que pasa hoy y cae con esa mutacion.

**Accesibilidad:** 0 Critical, 0 Major. Tab recorre CSV, cinco encabezados y tres enlaces, con contorno de 2 px y 24 px de
alto o mas; ordenar con Enter cambia `aria-sort`. Contraste: textos 5.71:1, celdas, enlaces y `*` 14.17:1.

**Datos:** conteos sumados, `n` a la vista, `None` sin perdidas. Chunk inicial 204.01 kB (203.89 antes). Sin migracion,
parser, Electron ni `.ps1`: nada que verificar en el PC.

Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (sin ideas nuevas: a 375 px los dos % quedan tras el scroll, ya es C22), validate-data (29/87, 50/121, 33/98 y 36/121 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (receta 3, pasada propia: 5 de 5 VERIFIED)

## Para el humano

(nada)
