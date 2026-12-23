# 158. Cuantas veces te metes en el primer duelo

estado: propuesto
candado: arquitecto 2026-12-23T19:52Z
rama: -
tipo: funcionalidad
epica: operadores
area: fullstack
prioridad: 3
fuente: ALCANCE.md O4 ([Refrag, rating explicado](https://refrag.gg/blog/refrag-rating-explained/))
archivos: -
turnos: po 20261222T1331Z-ci46UgC

## PR

## Que gana quien usa la app

Saber en que porcentaje de tus rondas estuviste en el primer duelo (lo ganaste o lo perdiste), por lado y por operador: separa el operador con el que entras del que juegas de ancla. Hoy la app dice cuantas aperturas ganas, no cuantas veces te metes.

## Criterios de aceptacion

- [ ] Por lado y por operador: rondas jugadas, rondas con apertura (`opening_kill` o `opening_death` en tu `RoundPlayer`), participacion (rondas con apertura / rondas jugadas) y, de esas, cuantas ganaste (`opening_kill`). Calculado sobre las filas ya importadas, sin columnas nuevas ni migracion, con los filtros globales.
- [ ] Se muestra en Operadores: una columna «En la apertura» (participacion) en la tabla de operadores por lado, o un panel propio si la tabla ya no admite columnas (lo decide el Arquitecto); con la muestra minima de operador de `docs/metricas.md`.
- [ ] Una ronda en la que no jugaste o sin bajas cuenta en el denominador como jugada sin apertura; un teamkill como primera baja sigue la regla que ya usan `opening_kill` y `opening_death` (no se redefine).
- [ ] Test de backend con un fixture de un operador con 4 rondas: 1 apertura ganada, 1 perdida y 2 sin apertura, que fije 50 % de participacion y 1 de 2 ganadas; vitest o e2e que vea la columna o el panel con `seed_demo`.
- [ ] Fila nueva en `docs/metricas.md` («Participacion en aperturas»).

## Fuera de alcance

- La misma cuenta por mapa (idea O20 de `ALCANCE.md`).
- Clasificar el rol de la ronda (O2) o tocar el rating.
- Cambiar como se decide la apertura (`pydissect/stats.py`).

## Diseno

## Implementacion

## Para el humano

(nada)
