# 173. Los sitios de la partida, contra tu historial en cada uno

estado: propuesto
candado: arquitecto 2026-12-24T00:58Z
rama: -
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F20 y R8 ([matchanalytics.eu](https://matchanalytics.eu/), «Best Site (with winrate)»)
archivos: -
turnos: po 20261223T2302Z-r6it29

## PR

## Que gana quien usa la app

En el detalle de una partida, una fila por sitio y lado: rondas ganadas y perdidas ahi, y al lado tu winrate de siempre en ese mismo sitio y
lado. Se ve si la perdiste donde siempre pierdes o si fue una excepcion, sin contar ronda por ronda ni abrir Tendencias.

## Criterios de aceptacion

Implementar despues de #165 (el mismo archivo y la misma regla de dejar afuera la partida que miras).

- [ ] Una fila por sitio y lado de la partida: rondas, ganadas y perdidas; una ronda sin ganador cuenta en rondas y en ninguna de las dos. La suma de
      las filas da las rondas de la partida con sitio y lado. Test.
- [ ] Al lado, tu historial en ese mapa, version, sitio y lado **sin contar esta partida**: winrate y rondas, con la regla de *Por mapa y sitio*. Las
      excluidas no entran. Test que falla si la propia partida entra.
- [ ] Con menos del minimo de *Por mapa y sitio* (15 rondas) el historial sale con aviso; sin ninguna ronda, una raya.
- [ ] Sin veredicto ni color de bueno o malo: son una a tres rondas por fila.
- [ ] Una sola consulta mas en el detalle, no una por ronda. Una partida sin sitio en ninguna ronda no muestra el panel.
- [ ] e2e en el detalle con `seed_demo` y consola limpia; fila en `docs/metricas.md`.

## Fuera de alcance

- Repetirlo en la pestaña de cada ronda y sumarlo al resumen que se copia.
- Elegir un «mejor sitio» de la partida: con dos rondas es azar.

## Notas del PO

- Junta F20 y R8: por separado serian dos tablas del mismo sitio en la misma pagina.
- Verificado en dev 2dab3de0: el detalle ya trae `site`, `my_side` y `my_team_won` de cada ronda; falta solo el historial, que sale de la regla de
  `by_site_side`. En `seed_demo` la ultima partida (Bank) tiene dos sitios y los dos lados.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
