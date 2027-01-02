# 173. Los sitios de la partida, contra tu historial en cada uno

estado: entregado
candado: -
rama: claude/equipo-dev/173-sitios-de-la-partida-con-tu-historial
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F20 y R8 ([matchanalytics.eu](https://matchanalytics.eu/), «Best Site (with winrate)»)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_sitios_de_partida.py, frontend/src/sitiosDePartida.js, frontend/src/sitiosDePartida.test.js, frontend/src/components/SitiosDePartida.jsx, frontend/src/pages/MatchDetail.jsx, frontend/e2e/sitios-de-partida.spec.js, frontend/e2e/partida-sin-rondas.json, docs/metricas.md
turnos: po 20261223T2302Z-r6it29, arquitecto 20261224T0004Z-r6it32, dev 20261224T0259Z-r6it49, dev 20261226T0931Z-cY3Cdu6, revisor 20270102T0404Z-r6it54, qa 20270102T0414Z-r6it57, release 20270102T0414Z-r6it57

## PR

`[equipo-dev][fullstack] El detalle compara cada sitio de la partida con tu historial ahí`. Sin migracion, `recompute` ni dependencias. Como probarlo y la corrida de `check.sh` del commit de
entrega, en el PR.

## Que gana quien usa la app

En el detalle de una partida, una fila por sitio y lado: rondas ganadas y perdidas ahi, y al lado tu winrate de siempre en ese mismo sitio y
lado. Se ve si la perdiste donde siempre pierdes o si fue una excepcion, sin contar ronda por ronda ni abrir Tendencias.

## Criterios de aceptacion

Implementar despues de #165 (el mismo archivo y la misma regla de dejar afuera la partida que miras).

- [x] Una fila por sitio y lado de la partida: rondas, ganadas y perdidas; una ronda sin ganador cuenta en rondas y en ninguna de las dos. La suma de
      las filas da las rondas de la partida con sitio y lado. Test.
- [x] Al lado, tu historial en ese mapa, version, sitio y lado **sin contar esta partida**: winrate y rondas, con la regla de *Por mapa y sitio*. Las
      excluidas no entran. Test que falla si la propia partida entra.
- [x] Con menos del minimo de *Por mapa y sitio* (15 rondas) el historial sale con aviso; sin ninguna ronda, una raya.
- [x] Sin veredicto ni color de bueno o malo: son una a tres rondas por fila.
- [x] Una sola consulta mas en el detalle, no una por ronda. Una partida sin sitio en ninguna ronda no muestra el panel.
- [x] e2e en el detalle con `seed_demo` y consola limpia; fila en `docs/metricas.md`.

## Fuera de alcance

- Repetirlo en la pestaña de cada ronda y sumarlo al resumen que se copia.
- Elegir un «mejor sitio» de la partida: con dos rondas es azar.

## Notas del PO

- Junta F20 y R8: por separado serian dos tablas del mismo sitio en la misma pagina.
- Verificado en dev 2dab3de0: el detalle ya trae `site`, `my_side` y `my_team_won` de cada ronda; falta solo el historial, que sale de la regla de
  `by_site_side`. En `seed_demo` la ultima partida (Bank) tiene dos sitios y los dos lados.

## Diseno

(arquitecto 20261224T0004Z-r6it32, sobre dev con la 166 y la 168) Filtros duros: pasa (texto y una consulta; sin migracion, `recompute`, red ni dependencias). Una sola regla para las dos pantallas:
de `by_site_side` sale `_por_sitio_y_lado(qs, *campos)` y de `media_del_mapa`, `_resto_del_mapa(match)` (mismo mapa y version, sin esta partida ni excluidas). `sitios_de_partida(match, rondas)` usa
las rondas que la vista ya armo, en el orden jugado, y suma `sites` a `/api/matches/<id>/`. El winrate del historial es ganadas / rondas con las sin ganador en el denominador, como *Por mapa y
sitio*; de la partida van conteos y no un porcentaje. Panel «Sitios de esta partida» despues de «Contra tu media», sin CSV ni color.

Skills: no aplica (tabla con precedente en el repo).
Skills del repo: statistical-analysis (denominador compartido y conteos en vez de tasas), testing-strategy (la regla en Django, los textos en vitest, la pantalla en e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261224T0259Z-r6it49 escribio el codigo en 30932d6d y su sesion murio sin cerrar; la retomo dev 20261226T0931Z-cY3Cdu6, con dev e233e4e6 y la 180 adentro)
Como el diseno: `_por_sitio_y_lado` sale de `by_site_side` (sus tests pasan sin tocarlos), `_resto_del_mapa` lo comparten `media_del_mapa` y `sitios_de_partida`, la clave
`sites` en `/api/matches/<id>/`, `sitiosDePartida.js`, `SitiosDePartida.jsx` despues de «Contra tu media» y la fila en `metricas.md` (y en `## Muestra minima`). Sin migracion,
`recompute` ni dependencias.

- **Criterios:** una fila por sitio y lado, `test_una_fila_por_sitio_y_lado` y `test_las_filas_suman_las_rondas_con_sitio_y_lado`; historial sin esta partida y sin excluidas,
  `test_la_propia_partida_no_entra_en_el_historial`, `test_las_excluidas_no_entran` y `test_una_excluida_se_compara_con_las_que_cuentan`; aviso y raya, `test_14_avisan_y_15_no`,
  `test_sin_historial` y los vitest de `textoHistorial` y de las notas; una consulta, `test_una_consulta_mas` (`assertNumQueries(1)`) y `test_sin_sitio_en_ninguna_ronda`;
  misma regla que *Por mapa y sitio*, `test_mismo_winrate_que_por_mapa_y_sitio`; pantalla, `sitios-de-partida.spec.js` (los tres casos de Bank y la partida sin sitios).
- **En rojo antes:** no quedo registrado en la sesion que murio. Visto ahora con mutaciones: sin el `exclude` de esta partida en `_resto_del_mapa` caen 6 de 11 en
  `test_sitios_de_partida`; contar como perdida la ronda sin ganador (`not my_team_won`) tira `test_una_fila_por_sitio_y_lado`.
- **Al retomar:** dev trajo `test_partida_sin_rondas`, que fija el JSON del detalle que sirve el e2e: se le sumo `sites` vacio a `frontend/e2e/partida-sin-rondas.json`
  (en `archivos:`).
- **Desvios:** «53% de 40» sin espacio antes del %, como el resto de los textos del frontend (`companerosPorLado.js`, `cierreDeRonda.js`), y no «53 % de 40» del diseno.

`verificar.sh`: VERDE 500601f94 (1781 tests backend, 663 vitest, 224 e2e); despues solo cambio esta ficha.

Skills: no aplica (tabla con precedente en el repo).
Skills del repo: verification-before-completion (verde a la vista arriba), test-driven-development (sin el rojo original: lo reemplazan las mutaciones de arriba).
OMC: plan=— · revisión=0 hallazgos (pasada propia del diff contra el diseno, sin subagente) · verificación=—

## Revision

2027-01-02 sobre abd8c581 (revisor 20270102T0404Z-r6it54). **Aprobar**, sin CRITICAL, HIGH ni MEDIUM. Cuenta aparte de 63 filas sin diferencias y 8 mutaciones de 8 caidas. Dos LOW que no frenan, a
`ALCANCE.md`: la nota de la raya dice «es la primera vez que juegas ese sitio» aunque lo hayas jugado en otra version del mapa, y a 360 px «De siempre» queda fuera de la vista. Cuando la 191 saque
del winrate la ronda sin ganador, «De siempre» cambia junto con *Por mapa y sitio*.

`verificar.sh`: VERDE abd8c5819 (1794 tests backend, 663 vitest, 224 e2e).

Skills del repo: verification-before-completion.
OMC: plan=— · revisión=2 hallazgos LOW (0 arreglados; pasada propia de los dos ejes, sin subagentes) · verificación=—

## QA 2027-01-02 sobre f10efa1d

(qa 20270102T0414Z-r6it57; dev b18b801f adentro) **Aprobada**: los seis criterios con evidencia. `verificar.sh`: VERDE f10efa1d7 (1794 tests backend, 663 vitest, 224 e2e), salida 0.

Tres bases aparte (vacia, armada con `factories.py` y `seed_demo`), `runserver` en cada una, `curl` y Chromium 1280, 640 y 360 px.

- **C1, una fila por sitio y lado:** SQL propio sobre la base contra `/api/matches/<id>/` en todas las partidas: 29 de `seed_demo` (63 filas, 61 con historial) y 8 armadas (9 filas), 0
  diferencias en orden, conteos, winrate y aviso. Con ronda sin ganador: 2 rondas, 0 ganadas, 1 perdida; las dos sin sitio o sin lado no salen.
- **C2, historial sin esta partida ni excluidas:** la armada con 9 excluidas ganadas en el mismo sitio da 50 % de 16, sin contarlas. Cruce con *Por mapa y sitio*: esta partida + «De siempre» =
  su fila en las 63 de `seed_demo`. Mutacion: con las excluidas adentro cae `test_las_excluidas_no_entran`.
- **C3, 15 rondas y raya:** en pantalla «33% de 15» sin `*`, «0% de 12*» y «—». Mutaciones: `<=` en el umbral y `hayPocas` sin mirar las rondas caen.
- **C4, sin veredicto ni color:** captura mirada; solo el chip de lado lleva color, como en el resto.
- **C5, una consulta y sin panel:** `test_una_consulta_mas`; partida sin rondas y partida sin sitios: 0 paneles en los tres anchos.
- **C6:** e2e en la corrida de arriba, consola limpia en todas las visitas, fila en `metricas.md` leida contra el codigo.
- **Bordes:** ids 0, -1, `abc` y 99999 dan 404; `page=-1`, `until=foo` y `map=zzz` dan 200; nick repetido y nombre de sitio de 150 letras, sin desborde de pagina; ningun 500 en los tres logs.
- **Mutaciones:** 5 de 5 caen (las tres de arriba, mezclar los lados del historial y la vista sin rondas).
- **Chunk inicial:** 206,69 kB, igual que dev.

Queda como idea en `ALCANCE.md`, sin frenar: los dos LOW de la revision, comprobados aca (la nota de la raya y «De siempre» fuera de la vista a 360 px). Borde sabido: una ronda en la que no hay fila
tuya cuenta en la partida y no en ningun historial, como en *Por mapa y sitio*.

Skills: cazar-bugs (funcion por funcion; su clase «consistencia» dio el cruce con *Por mapa y sitio*).
Skills del repo: accessibility-review (0 Critical, 0 Major: contraste minimo 5,71; a 360 px la tabla es una region con nombre, foco visible y flechas; los `th` sin `scope` ya son T10 y T45),
design-critique (1 menor: el orden de columnas a 360 px), validate-data (tasa con su `n`, sin division por cero ni promedio de promedios; a mano en `seed_demo`: Bank, A Executive en ataque 15/15 = 100 %,
en defensa 0/12 = 0 %), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia de la receta 3, sin subagente)

## Para el humano

(nada)
