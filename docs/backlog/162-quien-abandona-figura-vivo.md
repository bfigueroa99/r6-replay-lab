# 162. Quien abandona la partida figura vivo, y la definicion dice lo contrario

estado: propuesto
candado: arquitecto 2026-12-23T19:12Z
rama: -
tipo: bug
epica: -
area: backend
prioridad: 2
fuente: revision de la 141 (revisor 20261223T1706Z-r6it04): `docs/metricas.md`, fila **Rondas perdidas sobreviviendo** (ficha 139, en dev)
archivos: -
turnos: po 20261223T1706Z-r6it04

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

## Implementacion

## Revision

## QA

## Para el humano

- ¿Quien abandona la partida sin caer debe contar como vivo (como hoy) o como caido? Cambiarlo mueve KST y las tablas
  de supervivencia de partidas anteriores a Y9S1 y pide `recompute`. La ficha avanza igual: solo corrige el texto.
  - Respondido 2026-12-23 (Benjamin): se deja como vivo. Sin pregunta abierta.
