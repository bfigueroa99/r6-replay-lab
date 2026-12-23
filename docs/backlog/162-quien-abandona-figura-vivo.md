# 162. Quien abandona la partida figura vivo, y la definicion dice lo contrario

estado: entregado
candado: -
rama: claude/equipo-dev/162-quien-abandona-figura-vivo
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: revision de la 141 (revisor 20261223T1706Z-r6it04): `docs/metricas.md`, fila **Rondas perdidas sobreviviendo** (ficha 139, en dev)
archivos: docs/metricas.md
turnos: po 20261223T1706Z-r6it04, arquitecto 20261223T1800Z-r6it09, dev 20261223T1957Z-r6it15, revisor 20261223T2027Z-r6it18, qa 20261223T2005Z-r6it16, release 20261223T2005Z-r6it16

## PR

Titulo: `[equipo-dev][docs] Quien abandona la partida sin caer cuenta como vivo: la definición ya lo dice`

### Que cambia

La definición de *Rondas perdidas sobreviviendo* decía que quien se fue de la partida figura no vivo, y la app hace lo
contrario: figura vivo y suma como sobrevivido. Ahora la fila lo dice, explica por qué y avisa que desde Y9S1 el replay no
trae el abandono; *KST* y *Rondas que tu equipo ganó sin ti* remiten a ella. Ningún número cambia.

### Por que esto y no otra cosa

Ficha 162, bug encontrado al revisar la 141. La alternativa era cambiar la regla para que quien se va cuente como caído: mueve
KST y las tablas de supervivencia de partidas viejas y pide `recompute`. Benjamin decidió el 2026-12-23 dejarlo como vivo.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega; antes, sobre d6b1ffaa2, 1580 tests backend, 553 vitest y
  181 e2e.
- Tests nuevos: ninguno. La regla ya la fija `test_quien_se_fue_sin_caer_figura_vivo` (`tests/test_vivo_en_perdidas.py`), que
  cae si `PLAYER_LEAVE` pasa a contar como caída.
- QA: dos rondas perdidas iguales, una con `PlayerLeave` y otra con `Death`, `recompute` y la API: 2 perdidas, 1 vivo, 50 %;
  KST y supervivencia cuentan solo la del abandono, y el intento de clutch del compañero sale en las dos.
- OMC: revisión=0 hallazgos [dev] · revisión=0 hallazgos [revisor] · verificación=PASS [qa]. Todas en pasada propia, sin
  subagentes.
- Skills del repo: systematic-debugging, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Solo texto: sin código, migración ni `recompute`. No entra cambiar la regla.

### Como probarlo en 2 minutos

`grep -n PLAYER_LEAVE docs/metricas.md`: dos filas, las dos con «figura vivo». `cd backend; python manage.py test
tests.test_vivo_en_perdidas`: en verde.

### Para el humano

Nada: la pregunta ya está respondida.

### Candidatos descubiertos

Ninguno.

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

Solo texto, en tres filas de `docs/metricas.md`; el test de la regla ya habia llegado con la 141. Detalle en `git log`.

## Implementacion

(dev 20261223T1957Z-r6it15) Los tres cambios del diseno, tal cual. Causa: la fila de la 139 describia la regla del clutch
(`clutch_vs`, donde el que se fue sale de la ronda) para `survived`, que solo miran `Kill` y `Death`.

## Revision 2026-12-23 sobre 57d8cbb0

(revisor 20261223T2027Z-r6it18) 0 hallazgos. Veredicto: aprobar.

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
