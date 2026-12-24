# 180. Tus numeros por temporada

estado: propuesto
candado: arquitecto 2026-12-24 02:13
rama: -
tipo: funcionalidad
epica: temporada-y-modo
area: fullstack
prioridad: 2
fuente: ALCANCE.md A3, tramo 1
archivos: -
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44

## PR

## Que gana quien usa la app

Una tabla en Tendencias con una fila por temporada del juego (Y10S4, Y11S1...): partidas, partidas ganadas, rondas ganadas, K/D y rating. Se ve si mejoraste de una
temporada a otra, que es como se piensa el rango y hoy solo se aproxima eligiendo fechas a mano. El tramo siguiente es el filtro por temporada (idea A15).

## Criterios de aceptacion

- [ ] Un endpoint da una fila por temporada, de la mas nueva a la mas vieja, con partidas, ganadas sobre las que tienen resultado, rondas, winrate de ronda, K/D y rating.
      Test con dos temporadas y dos versiones de la misma, que suman en una fila.
- [ ] La temporada sale de `Match.game_version` (`Y11S3...` da `Y11S3`). Una version vacia o con otra forma va a «Sin temporada», no se descarta. Test.
- [ ] Orden por año y temporada, no alfabetico: `Y9S4` va antes que `Y10S1`. Test.
- [ ] Respeta los filtros globales y deja fuera las partidas excluidas (`test_excluir_partida.py`). Test.
- [ ] Panel «Por temporada» en Tendencias, con el aviso de muestra chica que usan las otras tablas y su nota de vacio. e2e.
- [ ] Fila en `docs/metricas.md`.

## Fuera de alcance

- El filtro global por temporada (A15) y comparar dos temporadas lado a lado.
- Nombres comerciales («Operation ...») y fechas de inicio: serian un catalogo a mano que se pudre.
- Rango o MMR: no estan en el `.rec`.

## Notas del PO

- `by_gamemode` (`aggregates.py`) y su panel «Por modo» son el molde: mismas columnas y misma regla de partidas ganadas.
- La ficha 124 ya muestra en Datos cuantas partidas hay por version; esto agrega como te fue.
- La temporada es la del juego que grabo el replay, no la del rango: una partida jugada el dia del cambio puede quedar en la vieja. Va en la ayuda del panel.
- Sin migracion ni `recompute`: `game_version` ya se guarda al importar.

## Diseno

## Implementacion

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

(nada)
