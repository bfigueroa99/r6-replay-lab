# 145. La ultima ronda antes del cambio de lado

estado: en curso 2026-12-23
candado: dev 2026-12-23T18:21Z
rama: claude/equipo-dev/145-ultima-ronda-antes-del-cambio-de-lado
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B20 (reverso de la ficha 58, primera ronda de cada mitad)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_mitades.py, frontend/src/ultimaDeMitad.js, frontend/src/ultimaDeMitad.test.js, frontend/src/pages/Trends.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1646Z-r6it01, dev 20261223T1800Z-r6it09

## PR

## Que gana quien usa la app

Tu winrate en la ronda que cierra cada mitad (la ultima antes de cambiar de
lado, sin prorroga) contra el resto de tus rondas de ese lado: si el equipo
afloja o aprieta cuando sabe que cambia. La ficha 58 ya mide la primera ronda
de cada mitad; esta mira la otra punta.

## Criterios de aceptacion

- [ ] Un agregado devuelve, por lado (`Attack`, `Defense`), `rounds`,
      `won` y `winrate` de las ultimas rondas de mitad y del resto de tus
      rondas de ese lado. La ultima de la mitad es la anterior a la primera
      tras el cambio (la regla de la ficha 58, `_primera_tras_el_cambio`),
      nunca una de prorroga. Test con una partida de 8 rondas con cambio en
      la R5: la R4 es la ultima de la mitad.
- [ ] Una partida que termino antes del cambio no tiene ultima de mitad: sus
      rondas van al resto. Test.
- [ ] Rondas sin ganador no entran al winrate (como el resto de las tablas
      de ronda). Test.
- [ ] Los filtros globales aplican sobre tu fila. Test de mapa.
- [ ] Se ve en Tendencias junto a la tabla de la primera ronda de cada mitad,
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

## Revision

## QA

## Para el humano

(nada)
