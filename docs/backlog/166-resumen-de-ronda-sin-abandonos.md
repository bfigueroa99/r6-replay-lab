# 166. El resumen de la ronda no ve a quien se fue

estado: propuesto
candado: arquitecto 2026-12-23T22:50Z
rama: -
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: lectura de `backend/replays/analytics/narrative.py` (po 20261223T2121Z-r6it20), reproducido sobre dev c0a4d7e9
archivos: -
turnos: po 20261223T2121Z-r6it20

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

## Implementacion

## Revision

## QA

## Para el humano

(nada)
