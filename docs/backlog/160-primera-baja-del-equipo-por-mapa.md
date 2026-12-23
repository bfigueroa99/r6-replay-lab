# 160. Que hace tu equipo con la primera baja, por mapa

estado: entregado
candado: -
rama: claude/equipo-dev/160-primera-baja-del-equipo-por-mapa
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B15
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_primera_baja.py, backend/tests/test_excluir_partida.py, frontend/src/primeraBaja.js, frontend/src/primeraBaja.test.js, frontend/src/components/PrimeraBaja.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/primera-baja.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T2121Z-r6it20, dev 20261223T2137Z-r6it23, revisor 20261223T2302Z-r6it29, qa 20261223T2331Z-r6it30, release 20261223T2331Z-r6it30

## PR

`[equipo-dev][fullstack] Qué hace tu equipo con la primera baja, por mapa y lado`. Panel nuevo en Tendencias: el winrate de ronda segun
que equipo saca la primera baja, por lado y por mapa. Sin migracion, `recompute` ni dependencias. Como probarlo: `seed_demo`,
`runserver` y abrir `/tendencias`. La corrida de `check.sh` sobre el commit de entrega, en el PR.

## Que gana quien usa la app

Por mapa y lado, cuantas rondas gana tu equipo cuando la primera baja es suya (tuya o de un compañero) y cuantas
cuando es del rival: en que mapa convierten la ventaja y en cual la tiran o remontan. Hoy Duelos cuenta tus propias
aperturas y Tendencias dice cuando llega la primera baja, pero ninguna de las dos la parte por mapa ni muestra el
winrate segun quien la saco.

## Criterios de aceptacion

- [x] Un agregado devuelve, por version de mapa y lado, y en total por lado: `rounds`, y para «abre tu equipo» y
      «abre el rival», sus rondas, las ganadas y el winrate. La apertura es la primera baja de la ronda, la misma de
      *Duelos de apertura*. Test con una ronda que abres tu, una que abre un compañero y una que abre un rival.
- [x] Solo cuenta una primera baja entre rivales (la regla de *Operadores que te abren*): un teamkill, una muerte sin
      autor o una ronda sin bajas no van a ningun grupo y se informan aparte. Test.
- [x] Una ronda sin ganador no entra al winrate. Test.
- [x] Los filtros globales aplican sobre tu fila de la ronda (test de lado y de mapa); una partida excluida no cuenta;
      cantidad de consultas constante.
- [x] Se ve en Tendencias, junto a «Cuándo llega la apertura»: tabla con el `n` de cada winrate a la vista y aviso de
      muestra chica; e2e con `seed_demo` y consola limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Cruzarlo con el segundo en que llega la primera baja (la tabla que ya existe).
- Decir que compañero la saca (idea C11).
- La señal del Coach sobre el mapa donde se tira la ventaja (idea B24).

## Diseno

(arquitecto 20261223T2121Z-r6it20, sobre dev c0a4d7e9) `GET /api/rounds/first-kill/` con los filtros globales, `first_kill_by_map` en tres
consultas fijas y el componente `PrimeraBaja.jsx` con su propio `useApi`. Lo que decide el diseno (el detalle, en `git log`):

- **Se lee del feed** (`_PRIMER_EVENTO`), no de `opening_kill`, que tambien queda puesta con un teamkill. Por eso difiere de *Primera
  baja tuya* de la tabla de arriba; con `seed_demo`, mas, porque el seed pone esa marca a mano.
- **El equipo se lee en esa ronda:** quien fue compañero ayer puede ser rival hoy. El total del lado suma conteos, no promedia mapas.
- **Lo que no entra** va a un solo cajon de `apart`: `no_winner`, `no_kills` u `other`. Una ronda sin lado no entra a nada.
- **Muestra:** `*` bajo 15 rondas del grupo, no de la fila. Sin color, delta ni «tu mejor mapa»: con 10 mapas, 2 lados y 2 grupos
  alguno sale extremo por azar.

Skills del repo: statistical-analysis, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2137Z-r6it23, sobre dev 1b33c231) El diseno completo. Pruebas: `tests.test_primera_baja` (15), `first-kill` en
`test_excluir_partida.py`, `primeraBaja.test.js` (8) y `e2e/primera-baja.spec.js` (2). **Desvio:** el agregado no mira el tipo del
evento, porque un `Death` no trae victima y ya cae en `other`. El e2e se escribio con el panel hecho: no se vio en rojo.
**De paso:** a 375 px Tendencias se desplaza de costado, con y sin este panel (idea T13 de `ALCANCE.md`).

Skills: tech-debt (de turno, skillsf99).
Skills del repo: test-driven-development, modern-web-guidance, ux-copy, validate-data, verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (1 arreglado: el desvio; pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-23 sobre bd12d678 (revisor 20261223T2302Z-r6it29). Sin hallazgos: un recuento a fuerza bruta sobre 200 rondas al azar da lo
mismo que el agregado, con y sin filtros, y tres mutaciones caen. Veredicto: aprobar. Detalle en `git log`.

Skills: data-visualization (de turno, skillsf99). Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia de los dos ejes, sin subagente) · verificación=—

## QA 2026-12-23 sobre fcbfd465

(qa 20261223T2331Z-r6it30) dev 2dab3de0 fusionado sin conflictos. Los cinco criterios pasan.

- **Base sembrada con `factories.py`** (script temporal; conteos fijados a mano antes de mirar la API). `GET /api/rounds/first-kill/`:

  | fila | abre tu equipo | abre el rival |
  |---|---|---|
  | Bank (id 10), ataque | 11 de 15 = 73,3 %, sin `*` | 4 de 14 = 28,6 %, con `*` |
  | Bank (id 11), defensa, tu equipo con indice 1 | 1 de 2 = 50 % | 0 de 1 = 0 % |
  | Oregon, ataque (un abandono antes de la primera baja) | 1 de 1 = 100 % | 0 rondas: «—», sin `*` |
  | Ataque, total | 12 de 16 = 75 % (el promedio de los mapas daria 86,7) | 4 de 14 = 28,6 % |

  Aparte: 1 sin ganador, 2 sin bajas (una, la de un jugador solo) y 3 de otros (teamkill, `Death`, un nick repetido sin fila en la ronda).
  33 en la tabla + 6 aparte = las 39 rondas con lado sembradas. La partida excluida no suma.
- **Bordes,** con esa base y con una vacia: `until=foo`, `page=-1`, `side=&map=`, `side=zzz`, `map=nada`, `map=bank`, `side=Defense`,
  `session=999`, `session=abc`, `days` enorme, `since` futuro, `operator=%00`, `site=x`, `gamemode`, `ranked_only`: 32 respuestas 200, los
  filtros recortan tambien `apart`. Seis rutas vecinas, 200 en las dos bases. Ningun traceback en el log.
- **Mutaciones:** tu equipo fijo en 0, sin el corte de teamkill y sin separar `map_id`: cada una hace caer el test que la nombra.
- **Chromium,** 1280 y 375 px: las dos tablas dicen lo mismo que la API, consola limpia.
- **Peso:** chunk inicial 205,8 -> 206,0 kB (+0,1 %); el de Tendencias, 42,3 -> 45,1 kB, se baja solo al abrir la pagina.

`verificar.sh`: VERDE fcbfd4657 (1658 tests backend, 605 vitest, 194 e2e).

Skills: cazar-bugs (de turno, skillsf99: su tabla de clases de entrada armo la base de arriba: bordes, datos por otra puerta,
consistencia; ningun bug, sin tests nuevos porque los de la ficha ya fijan esas reglas).
Skills del repo: accessibility-review (0 Critical, 0 Major: contraste minimo 5,71:1; todo se alcanza con Tab, con foco de 2 px; a 375 px
cada tabla es una region con nombre; Minor, los dos «Descargar CSV» se llaman igual, como en toda pagina con varias tablas),
design-critique (el `n` queda al lado de cada tasa y el gris separa lo chico; nada que anotar), validate-data (valores de la tabla,
sin promedio de promedios ni division por cero), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
