# 166. El resumen de la ronda no ve a quien se fue

estado: entregado
candado: -
rama: claude/equipo-dev/166-resumen-de-ronda-sin-abandonos
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: lectura de `backend/replays/analytics/narrative.py` (po 20261223T2121Z-r6it20), reproducido sobre dev c0a4d7e9
archivos: backend/replays/analytics/narrative.py, backend/tests/test_narrative.py, docs/metricas.md
turnos: po 20261223T2121Z-r6it20, arquitecto 20261223T2249Z-r6it27, dev 20261223T2230Z-r6it26, revisor 20261223T2332Z-r6it31, qa 20261224T0004Z-r6it32, release 20261224T0004Z-r6it32

## PR

`[equipo-dev][backend] El resumen de la ronda cuenta a quien abandona y distingue un teamkill`. Solo texto derivado del detalle de partida: sin
migracion, `recompute` ni dependencias. Como probarlo: `python manage.py test tests.test_narrative`. La corrida de `check.sh` sobre el commit
de entrega, en el PR.

## Que gana quien usa la app

Las frases que resumen cada ronda en el detalle de partida cuentan bien el tiempo en inferioridad cuando alguien se va, y no
llaman «duelo» a un teamkill. Hoy, si un compañero abandona, la app no dice que jugaste con uno menos, justo en la ronda que
eso explica.

## Criterios de aceptacion

- [x] Con 3 contra 3 y un compañero que se va a los 10 s, la frase de inferioridad suma desde ese momento: el mismo numero que
      si hubiera muerto ahi. Test con el caso de las notas (hoy no sale ninguna frase; tienen que ser 90 s de 120).
- [x] Si se va un rival, tu equipo no queda en inferioridad por eso. Quien ya cayo y despues se va no se descuenta dos veces.
      Test de los dos.
- [x] Una ronda que abre un teamkill no dice «perdió el primer duelo» ni «Nadie la vengó»: dice que fue un teamkill, de quien
      a quien, en segunda persona si fuiste tu. Test con un teamkill tuyo, uno sufrido y uno del rival.
- [x] Con `TRADE_WINDOW_SECONDS=5`, una apertura vengada a los 4 s dice quien la vengo y cuando, igual que con la ventana de 3 y
      un trade a los 2 s. Test.
- [x] Una ronda sin abandonos, sin teamkill y con la ventana de 3 s da las mismas frases que hoy (`test_narrative.py` pasa sin
      cambiar sus asserts).

## Fuera de alcance

- Frases nuevas en el resumen (idea F34) o cambiar el texto de las que estan bien.
- Tocar los numeros de Teamkills, trades o ventaja tirada: ya cuentan bien.

## Notas del PO

- Reproducido con `describe_round`: equipo de 3 contra 3, reloj de 180 a 60, `PlayerLeave` de un compañero en 170, baja tuya en 100
  y tu muerte en 80. No sale la frase. Con un `Death` en lugar del `PlayerLeave`: «De los 120s de acción, 90s se jugaron con tu
  equipo en inferioridad.»
- Un teamkill tuyo al abrir da «tu equipo perdió el primer duelo: <tu nick> mató a <compañero>. Nadie la vengó.»
- Causas: `_bajas` solo deja pasar `Kill` y `Death` (el resto de la app cuenta tambien `PLAYER_LEAVE`, `metrics.py`), y
  `TRADE_WINDOW = 3.0` esta fijo en `narrative.py` en vez de salir de `trade_window()`. Con otra ventana la frase cae en «Se vengó
  enseguida.»
- Es texto derivado: sin migracion ni `recompute`.

## Diseno

(arquitecto 20261223T2249Z-r6it27, sobre dev 1b33c231) Todo en `narrative.py`; el detalle, en `git log`:

- **Salidas:** `Kill`, `Death` y `PlayerLeave` restan un vivo, cada jugador una vez. Un abandono no es la primera baja: no es un duelo.
- **Reloj de un abandono:** en la preparacion baja de 45 a 0 y despues salta al de la accion. Si despues hay un reloj mayor, se fue en
  preparacion y cuenta desde el inicio; si nada lo delata se usa su reloj, que como mucho cuenta de menos.
- **Teamkill que abre:** autor y victima de la ronda, del mismo equipo y distintos; frase propia, sin duelo ni venganza.
- **Trade:** que lo hubo lo dice `traded`, calculado al importar; no se mide otra vez con la ventana de hoy.

Skills del repo: statistical-analysis, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2230Z-r6it26, sobre dev 2dab3de0) El diseno completo. Rojo antes del codigo: 12 fallas en 11 tests; los 18 de antes, sin
tocar. Cinco mutaciones en rojo. **Limite:** desde Y9S1 el `.rec` no trae el abandono (`pydissect/events.py`): vale para replays anteriores,
y `metricas.md` lo dice.

Skills del repo: systematic-debugging, test-driven-development, ux-copy, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-23 sobre 4ddc81fe (revisor 20261223T2332Z-r6it31). Sin hallazgos: 20.000 rondas al azar contra una cuenta segundo a segundo; solo
difieren 191 en que nada delata la preparacion (el limite del diseno). Sumo tres tests de borde. Veredicto: aprobar. Detalle en `git log`.

Skills: cazar-bugs (de turno, skillsf99). Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

## QA 2026-12-24 sobre c79c8c93

(qa 20261224T0004Z-r6it32) dev ac5dd981 (con la 160 y la 165) fusionado sin conflictos. Los cinco criterios pasan.

- **Base sembrada con `factories.py`** (script temporal; 3 contra 3, reloj 180 a 60, segundos calculados a mano) y leida por `/api/matches/1/`:

  | ronda | a mano | resumen |
  |---|---|---|
  | compañero se va en 170, baja tuya en 100, mueres en 80 | 70 + 20 | 90 s de 120 |
  | lo mismo con `Death` en vez del abandono | 90 | 90 s |
  | se va en preparacion (reloj 30) | 80 + 20 | 100 s |
  | se va un rival y despues mueres | 0 | sin frase |
  | cae en 170 y se va en 160 | 90 | 90 s |
  | se van los tres tuyos (150, 140, 130) | 90 | 90 s |
  | teamkill tuyo, sufrido y del rival | | la frase del diseno, sin duelo ni venganza |
- **Ventana de trade, de punta a punta con `recompute`:** con 5 s, «Seba la vengó 4s después»; al volver a 3 s sin `recompute`, la misma
  frase; con `recompute`, «Nadie la vengó».
- **Lo de hoy no cambia:** las 203 rondas de `seed_demo` dan el mismo texto que el modulo de dev.
- **Bordes,** con esa base y con una vacia: `page=-1`, `page=foo`, `until=foo`, `map=`, partida inexistente (404), partida de un jugador, ronda
  sin bajas, nick repetido en los dos equipos, suicidio; `overview` y `duels`, 200. Ningun traceback en el log.
- **Mutaciones:** sin `PlayerLeave` (8 fallas), lado del teamkill invertido (2) y tope de 3 s de vuelta (2). Sin mutar, 38 tests en verde.

`verificar.sh`: VERDE c79c8c934 (1686 tests backend, 613 vitest, 195 e2e).

Skills: choose-metrics (de turno, skillsf99: las partes de una metrica contra la fila de `metricas.md`: lleva su denominador, dice que cuenta,
que deja afuera y desde que temporada falta el dato).
Skills del repo: validate-data (tabla de arriba; duracion minima 1, sin division por cero), verification-before-completion. Sin
accessibility-review: no toca `frontend/src`.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
