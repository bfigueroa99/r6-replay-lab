# 162. Quien abandona la partida figura vivo, y la definicion dice lo contrario

estado: aprobado
candado: -
rama: claude/equipo-dev/162-quien-abandona-figura-vivo
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: revision de la 141 (revisor 20261223T1706Z-r6it04): `docs/metricas.md`, fila **Rondas perdidas sobreviviendo** (ficha 139, en dev)
archivos: docs/metricas.md
turnos: po 20261223T1706Z-r6it04, arquitecto 20261223T1800Z-r6it09, dev 20261223T1957Z-r6it15, revisor 20261223T2027Z-r6it18, qa 20261223T2005Z-r6it16

## PR

## Que gana quien usa la app

Que la definicion diga lo que el numero hace. Hoy *Rondas perdidas sobreviviendo* (Tendencias) dice que quien se fue
de la partida «figura no vivo, como en el resto de la app», y es al reves: figura vivo, y suma como sobrevivida.

Como se ve: `analyse_round` con un `PlayerLeave` de un jugador que no cayo lo deja con `died=False, survived=True`;
con un `Death` en su lugar, `died=True, survived=False`. Solo `Kill` y `Death` marcan `died`
(`pydissect/stats.py`, `player_round_stats`; `death_events` en `replays/analytics/metrics.py`). El clutch y el 1vX si
lo cuentan fuera de la ronda, asi que la app usa dos reglas. Desde Y9S1 el `.rec` no trae el abandono.

## Criterios de aceptacion

- [ ] La fila **Rondas perdidas sobreviviendo** de `docs/metricas.md` dice que quien se fue sin caer cuenta como vivo,
      por que (el import solo marca caido con una baja del feed) y que desde Y9S1 el abandono no se puede ver.
- [ ] Las otras filas que usan `survived` (**KST** y *Quién la sostiene*, en **Rondas que tu equipo ganó sin ti**) lo
      dicen o remiten a esa. `grep -n PLAYER_LEAVE docs/metricas.md` no deja ninguna que diga «no vivo».
- [ ] Un test de `analyse_round` fija las dos reglas en la misma ronda: con `PlayerLeave`, `survived=True`; con
      `Death`, `survived=False`. Si alguien cambia la regla, el test cae y obliga a tocar la definicion.
- [ ] Ningun numero de la app cambia: sin migracion ni `recompute`.

## Fuera de alcance

- Cambiar `survived` para quien se fue: mueve KST, supervivencia y las tablas de vivos que ya se muestran (P10).
- La fila de la 141, que la corrige su propia rama.

## Diseno

(arquitecto 20261223T1800Z-r6it09, sobre dev ef0fb04b) Filtros duros: pasa. Solo texto: ningun numero cambia, sin
migracion ni `recompute`.

**Premisa revisada.** El test que pide el tercer criterio ya existe en dev, llego con la 141:
`tests/test_vivo_en_perdidas.py`, `QuienSeFueTests.test_quien_se_fue_sin_caer_figura_vivo`. Pasa por `analyse_round` con
un `PlayerLeave` y un `Death` en la misma ronda; contar `PLAYER_LEAVE` como caida en `pydissect/stats.py` lo hace caer
(probado). No se escribe otro igual: el dev lo confirma con esa mutacion, la deshace y lo anota.

**Cambios, todos en `docs/metricas.md`:**
1. **Rondas perdidas sobreviviendo**: la frase «Quien se fue de la partida (`PLAYER_LEAVE`) figura no vivo, como en el
   resto de la app.» pasa a: «Quien se fue de la partida sin caer (`PLAYER_LEAVE`) figura vivo y suma a *Vivo*:
   `survived` solo es falso con un `Kill` que lo tiene de victima o un `Death` suyo. *1vX* y los intentos de clutch, en
   cambio, lo cuentan fuera de la ronda. Desde Y9S1 el `.rec` no trae el abandono y no se puede distinguir.»
2. **KST**: al final, «Sobrevivir es no tener baja en el feed: quien se fue sin caer cuenta como vivo (ver **Rondas
   perdidas sobreviviendo**).»
3. **Rondas que tu equipo ganó sin ti**, tras «Seguir vivo no es haber hecho las bajas.»: «Quien se fue sin caer figura
   vivo (ver **Rondas perdidas sobreviviendo**).»

No se tocan **Quién sigue vivo en las perdidas** (ya lo dice bien) ni las que cuentan el abandono fuera de la ronda
(1vX, Clutch, Estado al matar y al morir, Ventaja tirada): ahi es verdad. Ningun texto de la UI afirma lo contrario
(revisados Tendencias y Compañeros).

**Comprobacion:** `grep -n "no vivo" docs/metricas.md` sin resultados sobre abandono, y la puerta entera.
**Riesgo:** las filas vecinas las editan 144, 145 y 146; si chocan, es de contexto.

Skills: no aplica (solo texto).
Skills del repo: no aplica (solo texto).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T1957Z-r6it15, sobre dev d2b5174e) Los tres cambios del diseno en `docs/metricas.md`, tal cual: la frase
falsa de **Rondas perdidas sobreviviendo**, y la remision en **KST** y en **Rondas que tu equipo ganó sin ti**. Nada mas:
sin codigo, migracion ni `recompute`; ningun numero cambia. Vale la decision de Benjamin (2026-12-23): sigue como vivo.

**Criterio -> evidencia:**
- Primera fila y las otras dos: `git diff origin/dev -- docs/metricas.md` son esas tres filas. `grep -n PLAYER_LEAVE
  docs/metricas.md` da la fila corregida y **Quién sigue vivo en las perdidas**, las dos con «figura vivo»; `grep -c "no
  vivo" docs/metricas.md` da 0.
- Test de las dos reglas: ya estaba, `QuienSeFueTests.test_quien_se_fue_sin_caer_figura_vivo`
  (`tests/test_vivo_en_perdidas.py`). Mutacion: con `PLAYER_LEAVE` sumado al `elif` de `DEATH` en
  `pydissect/stats.py`, cae con «False is not True»; deshecha, vuelve a verde. No se agrega otro igual.
- Causa del bug: la fila de la 139 describia la regla del clutch (`clutch_vs`, donde el que se fue sale de la ronda) para
  una columna, `survived`, que solo miran `Kill` y `Death` (`player_round_stats` y `analyse_round`).

`verificar.sh`: VERDE 662464da1 (1580 tests backend, 553 vitest, 181 e2e).

Skills: no aplica (solo texto).
Skills del repo: systematic-debugging (la causa de arriba, leida en el codigo antes de tocar el texto).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 57d8cbb0

(revisor 20261223T2027Z-r6it18, dev d2b5174e ya incluido) Revision a ciegas del diff (tres filas de `docs/metricas.md`,
sin codigo) y despues la ficha. **0 hallazgos. Veredicto: aprobar.**

- **Lo que dice la fila es lo que hace el codigo.** `survived` nace como no caido y solo pasa a falso con un `Kill` que
  lo tiene de victima o un `Death` suyo (`analyse_round`; `player_round_stats` marca `died` igual). `clutch_vs` y
  `one_vx` si sacan al que se fue: en un 2v2, si a1 se va, a2 queda como
  ultimo vivo con un intento 1v2 (`clutch_vs` = 2, sonda). Desde `Y9S1` `events.py` no lee el mensaje, asi que el abandono no llega.
- **Criterio 1 y 2:** la fila corregida, **KST** y *Quién la sostiene* lo dicen o remiten; `grep "no vivo"` da 0. Las
  otras menciones de `PlayerLeave` (Estado al morir y al matar, Ventaja tirada, Quién te venga, 1vX, Clutch) hablan de la
  cuenta de vivos del feed, donde si sale: son correctas. **Sobrevives** («rondas donde no moriste») no contradice.
- **Criterio 3:** mutacion propia, `PLAYER_LEAVE` sumado al `elif` de `DEATH` en `player_round_stats`: cae
  `test_quien_se_fue_sin_caer_figura_vivo` («False is not True»), 1 de 80; deshecha, 80 en verde.
- **Criterio 4:** el diff no toca codigo ni migraciones. Respeta la respuesta de Benjamin del 2026-12-23.

`verificar.sh`: VERDE 57d8cbb00 (1580 tests backend, 553 vitest, 181 e2e).

Fuera de esta ficha, ya en dev: al seguir el enlace «Ronda N» del panel que describe la fila, excluir la partida devuelve
la ronda elegida a la del ancla. Va a `ALCANCE.md` como idea, no frena la 162.

Skills: click-path-audit (de turno: el enlace «Ronda N» del panel hasta el detalle; de ahi sale lo de arriba).
Skills del repo: verification-before-completion (cada afirmacion con su salida de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## QA 2026-12-23 sobre d6b1ffaa

(qa 20261223T2005Z-r6it16; `origin/dev` d2b5174e ya incluido) Solo cambian tres filas de `docs/metricas.md`: se probo que la app
hace lo que ahora dicen, de la base a la API.

- **Criterio 1, la fila corregida.** Una partida con dos rondas perdidas iguales, tu con un `PlayerLeave` en una y un `Death` en la
  otra, y despues `recompute`: `/api/rounds/lost-alive/` da 2 perdidas, 1 vivo, 50 %, y la reciente es la del abandono. En
  las dos tu compañero queda con `clutch_vs` 2: ahi si estas fuera de la ronda, como dice la fila. Desde Y9S1 `events.py`
  sale antes de leer el mensaje de texto (`code_version >= Y9S1`).
- **Criterio 2, KST y las demas.** En la misma base el Resumen da `kst_rounds` 1 y `survived` 1 de 2 rondas: la del abandono.
  `grep -n PLAYER_LEAVE docs/metricas.md` da dos filas, las dos con «figura vivo»; «no vivo», ninguna. En la UI, el panel de
  Compañeros ya avisa que vivo no dice si se fue.
- **Criterio 3, el test.** Contar `PLAYER_LEAVE` como caida en `player_round_stats` hace caer
  `test_quien_se_fue_sin_caer_figura_vivo` («False is not True»). Que un `Death` no marque caido solo lo hace caer si se rompe
  en las dos capas que lo escriben (`player_round_stats` y `death_events` de `analyse_round`): en una sola, la otra lo cubre y el
  resultado sigue bien. Deshechas, verde.
- **Criterio 4.** `git diff --name-only origin/dev...` son `docs/metricas.md` y esta ficha: ningun numero cambia.
- **Bordes.** `lost-alive`, `teammates` y `overview` con `until=foo`, `side=Defense`, `session=99`, `map=` y `page=-1`: 200. Base
  vacia: ceros y porcentaje nulo.

Sin `frontend/src`: accessibility-review y design-critique no aplican. Sin migracion: sin prueba de esquema.

`verificar.sh`: VERDE d6b1ffaa2 (1580 tests backend, 553 vitest, 181 e2e). Despues solo cambio esta ficha.

Skills del repo: validate-data (de turno; 0 hallazgos: 50 % recalculado a mano, 1 de 2, contra la API), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente)

## Para el humano

- ¿Quien abandona la partida sin caer debe contar como vivo (como hoy) o como caido? Cambiarlo mueve KST y las tablas
  de supervivencia de partidas anteriores a Y9S1 y pide `recompute`. La ficha avanza igual: solo corrige el texto.
  - Respondido 2026-12-23 (Benjamin): se deja como vivo. Sin pregunta abierta.
