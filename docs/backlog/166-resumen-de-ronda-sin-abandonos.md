# 166. El resumen de la ronda no ve a quien se fue

estado: aprobado
candado: release 2026-12-24T00:15Z
rama: claude/equipo-dev/166-resumen-de-ronda-sin-abandonos
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: lectura de `backend/replays/analytics/narrative.py` (po 20261223T2121Z-r6it20), reproducido sobre dev c0a4d7e9
archivos: backend/replays/analytics/narrative.py, backend/tests/test_narrative.py, docs/metricas.md
turnos: po 20261223T2121Z-r6it20, arquitecto 20261223T2249Z-r6it27, dev 20261223T2230Z-r6it26, revisor 20261223T2332Z-r6it31, qa 20261224T0004Z-r6it32

## PR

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

(arquitecto 20261223T2249Z-r6it27, sobre dev 1b33c231) Filtros duros: pasa (texto derivado; sin red, dependencias, migracion ni
`recompute`). Una forma obvia. Probado con un spike: `test_narrative.py` pasa sin tocarlo y las 203 rondas de `seed_demo` dan el mismo
texto, byte a byte, que hoy.

**Reglas**, las tres en `narrative.py`:

1. *Salidas.* `_salidas(events, equipos, inicio, fin)`, privada, recorre el feed y da `(momento, nick)` de cada jugador la primera vez que
   sale: `Kill` (victima), `Death` y `PlayerLeave` (actor). Un nick que no esta en la ronda o que ya salio no cuenta. `_desventaja` usa solo
   esto; `_bajas` queda para la apertura, porque un abandono no es un duelo.
2. *El reloj de un abandono.* **Falta en las notas del PO:** en la preparacion el reloj baja de 45 a 0 y despues salta al de la accion
   (`_track_clock` en `pydissect/events.py`). Quien se va en preparacion trae 30, por ejemplo: tomado tal cual sumaria 150 s de mas o de
   menos segun quien este abajo, y descuadraria todo lo que sigue. Si un `PlayerLeave` tiene despues algun evento con un reloj **mayor**,
   fue en preparacion y su momento es `clock_start`. Solo para `PlayerLeave`: en `Kill` y `Death` nada cambia. Todo momento se acota a
   `clock_end` por abajo. Si no hay evento posterior que lo delate, se usa su reloj, que como mucho cuenta de menos.
3. *Teamkill que abre.* `Kill` con autor y victima en la ronda, del mismo equipo y distintos (la regla de `esTeamkill` en `aperturas.js`;
   un suicidio queda como hoy). En vez de la frase del duelo, y sin la del trade:
   - tuyo: «La primera baja fue un teamkill: a los 20s mataste a Seba.»
   - sufrido: «La primera baja fue un teamkill: a los 20s te mató Seba.»
   - entre otros dos de tu equipo: «La primera baja fue un teamkill de tu equipo: a los 20s Seba mató a Nico.»
   - del rival: «La primera baja fue un teamkill del rival: a los 20s Kaid_ mató a Wamai.»

*Trade de la apertura:* se borra `TRADE_WINDOW` y **no** se reemplaza por `trade_window()`. Que hubo trade ya lo dice `traded`, calculado al
importar con la ventana de ese momento; con la ventana de `settings` el texto volveria a fallar si se cambia sin correr `recompute`. Alcanza
con la primera baja posterior sobre el asesino con margen >= 0. «Se vengó enseguida.» queda solo si esa baja no esta en el feed.

**Tests** en `test_narrative.py`, todos rojos con el codigo de hoy salvo los marcados (=), que fijan lo que no puede cambiar:
- `AbandonosTests`: `test_un_companero_que_se_va_deja_en_inferioridad` (3 contra 3, reloj 180 a 60, se va en 170, baja tuya en 100, tu muerte en 80:
  «De los 120s de acción, 90s»); `test_da_lo_mismo_que_si_hubiera_muerto`; `test_irse_en_preparacion_cuenta_desde_el_inicio` (reloj 30, y
  otro con 0: 100 s); `test_un_rival_que_se_va_no_te_deja_abajo` (se va un rival y despues mueres: 2 contra 2, sin frase);
  `test_caer_y_despues_irse_descuenta_una_vez` (muere en 170, se va en 160: 90 s) (=).
- `TeamkillQueAbreTests`: `test_tuyo`, `test_sufrido`, `test_entre_companeros`, `test_del_rival`; cada uno afirma la frase entera y que no
  aparecen «primer duelo», «abrió la ronda» ni «vengó». `test_un_suicidio_no_es_teamkill` (=).
- `AperturaTests`: `test_el_trade_dice_quien_con_una_ventana_mas_larga` (`TRADE_WINDOW_SECONDS=5`, trade a los 4 s: «amigo la vengó 4s después») y
  `test_no_depende_de_la_ventana_de_hoy` (el mismo evento con la ventana de vuelta en 3).
- `ApiTests`: `test_el_abandono_llega_al_detalle`: una ronda con un `Event` `PlayerLeave` por `/api/matches/<id>/`.

**`docs/metricas.md`**, tabla de «Resumen de la ronda»: la fila del primer duelo suma el teamkill; la de inferioridad dice que un
abandono resta su vivo desde que se fue, o desde el inicio de la accion si fue en preparacion, y que cada jugador se descuenta una vez.

**Orden:** tests en rojo -> `_salidas` y `_desventaja` -> teamkill -> trade -> metricas. No toca el frontend ni pide e2e: la pagina ya
pinta `summary` y ningun numero de `seed_demo` cambia.

**Puede romperse:** `test_textos_con_tildes.py` lee los literales de `narrative.py`: «mató» lleva tilde. Con la 160 y la 165 comparte solo
`metricas.md`, en otras secciones: no espera a ninguna.

**Verificacion manual:** una partida real en que alguien se fue: el texto de esa ronda contra su linea de tiempo.

Skills: no aplica.
Skills del repo: statistical-analysis (el tiempo se mide desde la salida y, si el dato es dudoso, cuenta de menos), testing-strategy
(todo en Django; el e2e no veria nada nuevo)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2230Z-r6it26, sobre dev 2dab3de0, con la 163 y la 164) El diseno completo, sin migracion, `recompute` ni dependencias.

**Causa** (fases 1 a 3 de systematic-debugging): la de las notas, reproducida con los tests antes de tocar el codigo: `_bajas` tira el
`PlayerLeave`, `_apertura` no mira si el autor es companero y `TRADE_WINDOW = 3.0` estaba fijo.

**Criterio -> test** (`tests.test_narrative`, 35; los 18 de antes sin tocar):
- Inferioridad desde que se va: `AbandonosTests.test_un_companero_que_se_va_deja_en_inferioridad` (90 s de 120),
  `test_da_lo_mismo_que_si_hubiera_muerto`, `test_irse_en_preparacion_cuenta_desde_el_inicio` (reloj 30 y 0: 100 s) y, por la API,
  `ApiTests.test_el_abandono_llega_al_detalle`.
- Rival que se va y doble descuento: `test_un_rival_que_se_va_no_te_deja_abajo`, `test_caer_y_despues_irse_descuenta_una_vez`.
- Teamkill que abre, con la frase entera: `TeamkillQueAbreTests` (tuyo, sufrido, entre companeros, del rival; un suicidio y un autor que
  no esta en la ronda no lo son).
- Trade: `test_el_trade_dice_quien_con_una_ventana_mas_larga`, `test_no_depende_de_la_ventana_de_hoy`.
- Lo de hoy no cambia: los 18 tests viejos y las 203 rondas de `seed_demo`, con el texto identico al del modulo anterior.

**Rojo antes del codigo:** 12 fallas en 11 tests, cada una con la frase vieja (p. ej. `None != 'De los 120s de acción, 90s...'`).

**Agregado al diseno:** cuatro tests: `test_un_reloj_en_cero_al_final_no_pasa_del_cierre` (sin el, quitar el tope de `clock_end` no
rompia nada), `test_irse_no_es_la_primera_baja`, `test_un_autor_que_no_esta_en_la_ronda_no_es_teamkill` y
`test_vengada_sin_la_baja_en_el_feed_no_inventa_quien`.

**Mutaciones,** cinco, todas en rojo y deshechas: sin la regla de la preparacion, sin el descuento unico, suicidio como teamkill, la ventana
de 3 s de vuelta y sin el tope de `clock_end`. **Base al azar** (219 rondas con abandonos, teamkills y `Death`): cambian 88 y las 88 tienen
abandono, teamkill que abre o un jugador que cae dos veces en el feed.

**Limite:** desde Y9S1 el `.rec` no trae el abandono (`pydissect/events.py`), asi que lo del abandono vale para replays anteriores;
`metricas.md` lo dice.

`verificar.sh`: VERDE 94f909614 (1660 tests backend, 597 vitest, 192 e2e). Despues solo cambio esta ficha.

Skills: no aplica (el diseno resuelve todo).
Skills del repo: systematic-debugging (causa, arriba), test-driven-development (rojo, arriba), ux-copy (frases del diseno: dicen quien a
quien, sin veredicto), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 4ddc81fe

(revisor 20261223T2332Z-r6it31) Pasada propia a ciegas con `revision.md`, sin subagentes; la ficha se releyo despues, contra los criterios.

**Sin hallazgos que corregir.** Lo que se probo:
- **Oraculo aparte.** 20.000 rondas al azar (1 a 5 por equipo, abandonos en preparacion y en accion, `Death`, teamkills, quien cae y despues
  se va): los segundos en inferioridad contra una cuenta segundo a segundo de los vivos. Coinciden 19.809; en las otras 191 la preparacion no se
  puede reconocer (ningun evento posterior con un reloj mayor) y el numero no coincide: es el limite que ya acepta el diseno. Contra el modulo
  de dev el texto cambia en 11.006, y ninguna es una ronda sin abandono ni teamkill que abre.
- **Por la API**, base de `seed_demo`: 203 rondas, 0 textos distintos a los de dev. Al sembrar en una un teamkill sufrido y un abandono en
  preparacion cambia solo esa: «La primera baja fue un teamkill: a los 35s te mató Seba.» y 125 s abajo (3 contra 3 desde el inicio,
  2 contra 3 desde tu muerte, 145 a 20), que da la cuenta a mano.
- **Bordes sueltos:** ronda vacia, un solo jugador, sin tu fila, reloj nulo, todos se van, trade con margen 0 y trade del rival. Ninguno rompe.

**Criterios:** los cinco tienen test y los 18 de antes siguen sin tocar. El diff no sale de `archivos:`; las tres filas de `metricas.md` dicen
lo que hace el codigo; comentarios sin tildes y frases con tildes.

**Tests agregados** (3, verdes): `test_cualquier_evento_posterior_delata_la_preparacion`, `test_quien_no_esta_en_la_ronda_no_resta_al_irse` y
`test_irse_y_despues_figurar_caido_descuenta_una_vez`. El primero cubre un hueco: mirar solo las bajas para reconocer la preparacion no
rompia ningun test.

**Mutaciones,** seis: cinco en rojo (solo bajas posteriores, sin descuento unico, sin tope de `clock_end`, ventana de 3 s de vuelta, equipos al
reves). Sobrevive aplicar la regla de la preparacion tambien a `Kill` y `Death`: solo se nota si el reloj sube despues de una baja, que
el juego no hace; no pide test.

`verificar.sh`: VERDE 4ddc81fe9 (1663 tests backend, 597 vitest, 192 e2e). Despues solo cambio esta ficha. Mientras tanto dev sumo la 165
(#183): `git merge-tree` da sin conflictos; la fusion y su `check.sh` quedan para la QA.

Skills: no aplica.
Skills del repo: verification-before-completion (salidas de arriba). De turno (skillsf99): cazar-bugs, los bordes y el oraculo.
OMC: plan=— · revisión=0 hallazgos (pasada propia, sin subagente) · verificación=—

Veredicto: aprobar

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
