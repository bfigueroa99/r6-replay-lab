# 166. El resumen de la ronda no ve a quien se fue

estado: en curso 2026-12-23
candado: dev 2026-12-23T23:19Z
rama: claude/equipo-dev/166-resumen-de-ronda-sin-abandonos
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: lectura de `backend/replays/analytics/narrative.py` (po 20261223T2121Z-r6it20), reproducido sobre dev c0a4d7e9
archivos: backend/replays/analytics/narrative.py, backend/tests/test_narrative.py, docs/metricas.md
turnos: po 20261223T2121Z-r6it20, arquitecto 20261223T2249Z-r6it27, dev 20261223T2230Z-r6it26

## PR

## Que gana quien usa la app

Las frases que resumen cada ronda en el detalle de partida cuentan bien el tiempo en inferioridad cuando alguien se va, y no
llaman «duelo» a un teamkill. Hoy, si un compañero abandona, la app no dice que jugaste con uno menos, justo en la ronda que
eso explica.

## Criterios de aceptacion

- [ ] Con 3 contra 3 y un compañero que se va a los 10 s, la frase de inferioridad suma desde ese momento: el mismo numero que
      si hubiera muerto ahi. Test con el caso de las notas (hoy no sale ninguna frase; tienen que ser 90 s de 120).
- [ ] Si se va un rival, tu equipo no queda en inferioridad por eso. Quien ya cayo y despues se va no se descuenta dos veces.
      Test de los dos.
- [ ] Una ronda que abre un teamkill no dice «perdió el primer duelo» ni «Nadie la vengó»: dice que fue un teamkill, de quien
      a quien, en segunda persona si fuiste tu. Test con un teamkill tuyo, uno sufrido y uno del rival.
- [ ] Con `TRADE_WINDOW_SECONDS=5`, una apertura vengada a los 4 s dice quien la vengo y cuando, igual que con la ventana de 3 y
      un trade a los 2 s. Test.
- [ ] Una ronda sin abandonos, sin teamkill y con la ventana de 3 s da las mismas frases que hoy (`test_narrative.py` pasa sin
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

## Revision

## QA

## Para el humano

(nada)
