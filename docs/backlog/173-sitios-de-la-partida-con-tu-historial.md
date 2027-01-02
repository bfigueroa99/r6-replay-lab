# 173. Los sitios de la partida, contra tu historial en cada uno

estado: aprobado
candado: release 2027-01-02 04:25
rama: claude/equipo-dev/173-sitios-de-la-partida-con-tu-historial
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F20 y R8 ([matchanalytics.eu](https://matchanalytics.eu/), «Best Site (with winrate)»)
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_sitios_de_partida.py, frontend/src/sitiosDePartida.js, frontend/src/sitiosDePartida.test.js, frontend/src/components/SitiosDePartida.jsx, frontend/src/pages/MatchDetail.jsx, frontend/e2e/sitios-de-partida.spec.js, frontend/e2e/partida-sin-rondas.json, docs/metricas.md
turnos: po 20261223T2302Z-r6it29, arquitecto 20261224T0004Z-r6it32, dev 20261224T0259Z-r6it49, dev 20261226T0931Z-cY3Cdu6, revisor 20270102T0404Z-r6it54, qa 20270102T0414Z-r6it57, release 20270102T0414Z-r6it57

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

(arquitecto 20261224T0004Z-r6it32, sobre dev con la 166 y la 168; la 165 ya esta en dev) Implementar despues de #161 y #167: comparten `views.py` y `aggregates.py`, en otros
bloques. Con la 174 (en papel) comparte `MatchDetail.jsx`, aca solo un import y una linea. Filtros duros: pasa (texto y una consulta; sin migracion, `recompute`, red ni
dependencias). Una forma obvia, la de `media_del_mapa`. La consulta se probo en un spike.

**Una sola regla para las dos pantallas.** De `by_site_side` se saca `_por_sitio_y_lado(qs, *campos)`: excluye sitio y lado vacios, agrupa por `campos`, `round__site` y
`round__my_side` y anota `rounds`, `rounds_won`, `rounds_lost`. `by_site_side` le pasa `*_MAPA` y no cambia lo que devuelve (sus tests pasan sin tocarlos).

**Agregado**, debajo de `media_del_mapa`: `sitios_de_partida(match, rondas) -> dict`.
- `rondas` son las que la vista ya armo (`site`, `my_side`, `my_team_won`): no se consultan de nuevo. Una sin sitio o sin lado no entra.
- Historial: `_por_sitio_y_lado` sobre el mismo `resto` de `media_del_mapa` (mismo `map_slug` y `map_id`, sin esta partida, sin excluidas). Ese filtro se extrae a
  `_resto_del_mapa(match)` y lo usan los dos.
- Devuelve `{"min_rounds": MAPA_SITIO_MIN_RONDAS, "rows": [...]}`, en el orden en que se jugo cada sitio y lado por primera vez. Fila: `site`, `side`, `rounds`, `won`, `lost` y
  `history` = `{"rounds", "winrate", "low_sample"}`. Sin historial: `rounds: 0`, `winrate: null`, `low_sample: true`.
- Una sola consulta, y ninguna si no hay filas. `match_detail` suma la clave `sites`.

**Numeros (statistical-analysis).** El winrate del historial es ganadas / rondas, con las sin ganador en el denominador: la regla de *Por mapa y sitio*, para que un mismo sitio no diga
dos cosas en dos paginas. Difiere de esa tabla solo en que aca falta esta partida. De la partida se muestran conteos y **no** un porcentaje: con una a tres
rondas seria 0, 50 o 100. Sin diferencia, color ni veredicto.

**Frontend:**
- `sitiosDePartida.js`: `filasSitios(sites)` (con `clave` y `orden`), `textoHistorial(history)`: «53 % de 40», «0 % de 12*» o «—»; `hayPocas(filas)`, que no cuenta las de «—».
- `components/SitiosDePartida.jsx` recibe `sites` y `mapa`; sin filas devuelve `null`. En `MatchDetail.jsx` va despues de `<ContraTuMedia>`. Titulo «Sitios de esta partida». Hint: «Cuántas ganaste en
  cada sitio y, al lado, tu winrate de siempre ahí en <mapa>, sin contar esta partida.» Columnas: Sitio (`wrap`), Lado (`SideChip`), Rondas, Ganadas, Perdidas, «De siempre» (`help`: «Tu
  winrate en ese sitio y lado, y de cuántas rondas sale. Un * marca menos de 15.»). Sin `csvName`: el CSV por sitio ya esta en Tendencias. Pie con el `*` si hay pocas, y «— es la primera vez que
  juegas ese sitio de ese lado, sin contar las excluidas.» si hay alguna.

**Tests (testing-strategy: la regla en Django, los textos en vitest, la pantalla en e2e).** `test_sitios_de_partida.py`:
- `test_una_fila_por_sitio_y_lado` (en el orden jugado; una sin ganador suma en `rounds` y en ninguna otra) y `test_las_filas_suman_las_rondas_con_sitio_y_lado`.
- `test_la_propia_partida_no_entra_en_el_historial`: falla si entra. `test_las_excluidas_no_entran` y `test_una_excluida_se_compara_con_las_que_cuentan`.
- `test_no_mezcla_versiones_del_mapa_ni_lados`; `test_14_avisan_y_15_no`; `test_sin_historial`; `test_sin_sitio_en_ninguna_ronda` (`rows` vacia y 0 consultas).
- `test_mismo_winrate_que_por_mapa_y_sitio`: con otra partida como unica diferencia, los dos agregados dan lo mismo, tambien con una ronda sin ganador.
- `test_una_consulta_mas`: `assertNumQueries(1)`.
- e2e `sitios-de-partida.spec.js`, consola limpia. La ultima partida de `seed_demo` (Bank) trae los tres casos, comprobado: «A Executive, A Archives» en ataque, 2 ganadas y 100 % de
  15 sin `*`; en defensa, 1 perdida y 0 % de 12 con `*`; «A Vault, A Gold Partition», sin historial en los dos lados.

**`docs/metricas.md`**: fila **Sitios de esta partida** debajo de *Por mapa y sitio*, y la linea de esa en `## Muestra minima` nombra las dos pantallas.

**Orden:** extraer `_por_sitio_y_lado` y `_resto_del_mapa` con los tests de hoy en verde -> tests nuevos en rojo -> agregado y vista -> vitest -> panel -> e2e -> `metricas.md`.

**Puede romperse:** un test que fije cuantas consultas hace `/api/matches/<id>/` (sube en 1) y los e2e del detalle que cuentan `tbody tr` o buscan un sitio por texto sin acotar al
panel de Rondas. `NO_AGREGADOS` de `test_excluir_partida.py` ya cubre `match-detail`: su comentario pasa a nombrar tambien `sites`.

**Verificacion manual:** abrir una partida propia y comparar «De siempre» con *Por mapa y sitio* de Tendencias filtrado por ese mapa, restando las rondas de esta.

Skills: no aplica (tabla con precedente en el repo).
Skills del repo: statistical-analysis (denominador compartido y conteos en vez de tasas, arriba), testing-strategy (reparto de arriba).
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

2027-01-02 sobre abd8c581 (revisor 20270102T0404Z-r6it54), con dev b18b801f (la #192 de la 176) fusionado sin conflictos. Diff leido antes que esta ficha. **Aprobar**, sin CRITICAL, HIGH ni MEDIUM.

- **Cuenta aparte** en la app con `seed_demo`, desde las rondas del JSON de cada detalle: 29 partidas, 63 filas (61 con historial), 0 diferencias en orden, rondas, ganadas, perdidas, winrate y aviso.
- **Mutaciones:** 8 de 8 caen (version del mapa, la propia partida, orden jugado, ronda sin lado, 14 contra 15, la consulta de mas sin filas, la ronda sin ganador como perdida, otro denominador).
- **Recorrido de clics** (click-path-audit): partida anterior y volver atras cambian las filas por las de esa partida; excluirla y volver a contarla no mueve el panel, como dice `metricas.md`. Consola limpia.
- **Criterios:** los seis cubiertos por los tests que nombra Implementacion. El diff toca fuera de `archivos:` solo el comentario de `test_excluir_partida.py`, que el diseno pedia.
- **Con la 191:** cuando la ronda sin ganador salga del winrate, «De siempre» cambia junto con *Por mapa y sitio*; la 191 ya lo lista. No se toca aca.

Hallazgos que no frenan:

- [bug] [LOW] frontend/src/components/SitiosDePartida.jsx:43
  Que pasa: la nota de la raya dice «es la primera vez que juegas ese sitio de ese lado» aunque lo hayas jugado en otra version del mapa.
  Por que es cierto: el historial filtra por `map_id`; con rondas en ese sitio y lado solo en la version vieja da 0 y sale la raya (`test_no_mezcla_versiones_del_mapa_ni_lados` fija ese filtro).
  Arreglo sugerido: decir lo de `metricas.md`, «— no hay otra ronda tuya en ese sitio y lado de este mapa, sin contar las excluidas».
- [estilo] [LOW] frontend/src/components/SitiosDePartida.jsx:17
  Que pasa: a 360 px de ancho «Perdidas» y «De siempre», la comparacion que da sentido al panel, quedan fuera de la vista.
  Por que es cierto: captura a 360 x 800 con la ultima partida de `seed_demo`; se llega desplazando la tabla y la pagina no desborda (0 px), pero las notas del * y la raya hablan de una columna que no se ve.
  Arreglo sugerido: poner «De siempre» despues de Lado.

`verificar.sh`: VERDE abd8c5819 (1794 tests backend, 663 vitest, 224 e2e); despues solo cambio esta ficha.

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
