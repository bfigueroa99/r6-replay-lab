# 165. Esta partida contra tu media en ese mapa

estado: aprobado
candado: -
rama: claude/equipo-dev/165-esta-partida-contra-tu-media-del-mapa
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 3
fuente: ALCANCE.md E17
archivos: frontend/e2e/partida-sin-rondas.json, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_media_del_mapa.py, backend/tests/test_excluir_partida.py, frontend/src/compararPartidas.js, frontend/src/mediaDelMapa.js, frontend/src/mediaDelMapa.test.js, frontend/src/pages/MatchDetail.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2215Z-r6it25, revisor 20261223T2302Z-r6it29, qa 20261223T2257Z-r6it28

## PR

## Que gana quien usa la app

En el detalle de una partida, junto a tus numeros, cuanto quedaste por encima o por debajo de lo que haces siempre en ese
mapa. Responde si jugaste bien o si solo ganaron, sin abrir otra pagina ni restar de cabeza.

## Criterios de aceptacion

- [x] `/api/matches/<id>/` trae tu media en el mismo mapa y version (`map_slug` y `map_id`), **sin contar esa partida**:
      rondas, partidas, winrate de rondas, KPR, KST y rating. Test que falla si la propia partida entra en la media.
- [x] Las partidas excluidas no entran en la media. El detalle de una partida excluida se sigue viendo, comparado contra
      las que si cuentan. Test.
- [x] Dos versiones del mismo mapa no se mezclan. Test.
- [x] Se ve la diferencia de esas cuatro cifras contra la media, con signo y unidad (puntos en los porcentajes) y con las
      rondas de la media a la vista. El sentido se lee sin depender del color.
- [x] Con menos de 15 rondas en el resto del mapa (el minimo de Mapa de `metricas.md`) no se muestra la diferencia, y una
      nota dice cuantas rondas hay. Sin ninguna otra partida en el mapa, la nota dice que es la primera.
- [x] e2e en el detalle con `seed_demo` y consola limpia. Fila en `docs/metricas.md`: dice que una sola partida es muestra
      chica y que la diferencia describe esa partida, no una tendencia.

## Fuera de alcance

- Comparar por sitio (idea R8), por lado o por operador.
- Un veredicto («jugaste mal») o una señal del Coach.
- Sumarlo al resumen que se copia como texto.

## Notas del PO

- Verificado en dev c0a4d7e9: el detalle solo trae `my_totals` (`backend/replays/views.py:726`) y ninguna pantalla lo
  compara con el historial; `by_map` ya agrupa por slug y version.
- Los filtros globales no aplican: el detalle de una partida no los usa.
- Rating: el mismo `rating_baseline()` en los dos lados, para que se puedan restar.

## Diseno

(arquitecto 20261223T2112Z-r6it19, sobre dev c0a4d7e9) Filtros duros: pasa (columnas ya guardadas; GET, sin red, dependencias,
migracion ni `recompute`). Una forma obvia: la tabla de *Comparar dos partidas* (ficha 101), con tu media en la segunda columna.

**Regla.** Media = `totals()` sobre `rondas_contables()` con el `map_slug` y el `map_id` de la partida, **sin** esa partida. Son rondas
juntas, no promedio de partidas. `rondas_contables` ya deja fuera las excluidas; una partida excluida se compara igual contra
las que cuentan. El rating de los dos lados usa el mismo `rating_baseline()`, calculado una vez y pasado a los dos `totals()`: se
pueden restar. `map_id` 0 (sin version guardada) es su propio grupo, como en Mapas.

**Que no dice (statistical-analysis).** Una partida son unas 7 rondas: con un winrate real de 50 %, el azar solo la mueve unos 19
puntos. La diferencia describe esta partida; no lleva color de bueno o malo, solo signo, y el `hint` lo dice. El piso de 15 es de
las rondas de la **media**, que son el lado estable.

**API.** `/api/matches/<id>/` suma `map_average`: `{"matches", "rounds", "winrate", "kst_pct", "kpr", "rating", "min_rounds": 15}`. Con 0
rondas, los conteos en 0 y las cifras en `null`. Una consulta mas que hoy por el agregado; `rating_baseline()` se comparte.

**Archivos:**
- `backend/replays/analytics/aggregates.py`, debajo de `totals`: `MEDIA_MAPA_MIN_RONDAS = 15` y `media_del_mapa(match, baseline)`, que
  devuelve solo esas claves.
- `backend/replays/views.py`, `match_detail`: `baseline = agg.rating_baseline()` para `my_totals` y `map_average`.
- `backend/tests/test_media_del_mapa.py`: `test_la_propia_partida_no_entra_en_su_media` (cae si se saca el `exclude`);
  `test_junta_las_rondas_y_no_promedia_las_partidas` (partidas de distinto largo); `test_las_excluidas_no_entran`;
  `test_una_excluida_se_compara_con_las_que_cuentan`; `test_dos_versiones_del_mapa_no_se_mezclan`; `test_unica_partida_en_el_mapa`
  (ceros y `null`); `test_los_ratings_comparten_base` (la suma de los dos ratings, ponderada por rondas, da el de `by_map`).
- `backend/tests/test_excluir_partida.py`: `match-detail` sigue en `NO_AGREGADOS`, pero ahora lleva un numero agregado: su comentario
  lo dice y remite a `test_media_del_mapa.py`.
- `frontend/src/compararPartidas.js`: exporta `filaNumerica` (hoy privada), que ya redondea antes de restar y pone el signo.
- `frontend/src/mediaDelMapa.js` + `.test.js`, sin React: `filasContraMedia(mios, media)` -> cuatro filas (Rondas ganadas, KST, KPR, Rating;
  «pts» en las dos primeras) o `[]` con menos de 15 rondas de media o sin rondas tuyas; `notaMedia(media, mapa)`: «Es tu primera
  partida en Bank.», «Solo tienes 7 rondas más en Bank: hacen falta 15 para comparar.» (y singular), o con muestra «Tu media son
  63 rondas de 9 partidas en Bank, sin contar esta.».
- `frontend/src/pages/MatchDetail.jsx`: panel «Contra tu media en <mapa>» justo debajo de las tarjetas y antes de los stacks. Tabla
  (`DataTable`, sin orden) con Cifra, Esta partida, Tu media y Diferencia; la nota siempre. `hint`: «Una partida son pocas
  rondas: esto describe cómo te fue en esta, no si mejoraste.» Sin tu fila en la partida (`my_totals.rounds` 0), sin panel. La
  partida esta importada: el aviso de excluida que ya existe alcanza.
- `frontend/e2e/humo.spec.js`: `el detalle compara la partida con tu media en el mapa`: la mas nueva de `seed_demo` (Bank, 7 rondas contra 63
  de 9 partidas): KST 71 % contra 41 %, «+30 pts»; KPR 0,71 contra 0,49, «+0.22»; rating 1,31 contra 1,01; los valores se leen de la
  API. Con la respuesta interceptada a 7 rondas, la nota y ninguna tabla. Consola limpia.
- `docs/metricas.md`: fila **Contra tu media en el mapa** y su linea en la tabla de muestra minima (15: no sale la diferencia).

**Orden:** tests de Django en rojo -> agregado y vista -> vitest -> helper -> panel -> e2e -> metricas.

**Puede romperse:** los `assertNumQueries` del detalle, si alguno lo fija, suben en uno como mucho. *Copiar resumen* no cambia. El redondeo:
la diferencia es entre lo que se ve (71 - 41 = 30), que es lo que hace `filaNumerica`.
Pisa `aggregates.py`, `views.py`, `humo.spec.js` y `metricas.md` con la 164, la 158 y la 159: conflicto de contexto, no de logica.

**Verificacion manual:** en Mapas, la fila del mapa menos esta partida, a mano: (rondas ganadas del mapa - las de esta) / (rondas - las de esta).

Skills: no aplica (tabla nueva con un armado que ya existe).
Skills del repo: statistical-analysis (denominador, piso de la media y por que la diferencia va sin color), testing-strategy (regla en
Django, textos en vitest, panel en e2e)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2215Z-r6it25, sobre dev 1b33c231) El diseno completo: `media_del_mapa` y `map_average` en el detalle, `mediaDelMapa.js`, el
panel «Contra tu media en <mapa>» debajo de las tarjetas, y su fila y su minimo en `metricas.md`.

**Criterio -> prueba:**
1. La propia partida no entra: `test_la_propia_partida_no_entra_en_su_media` y `test_junta_las_rondas_y_no_promedia_las_partidas`.
2. Excluidas: `test_las_excluidas_no_entran` y `test_una_excluida_se_compara_con_las_que_cuentan`.
3. Versiones: `test_dos_versiones_del_mapa_no_se_mezclan`.
4. Signo, unidad y rondas a la vista: vitest «cuatro cifras con signo...», «la diferencia es la de lo que se ve» y el e2e. Sin color.
5. Minimo: vitest «con 14 rondas de media no hay filas y con 15 si» y las notas; el e2e con la respuesta a 7 rondas.
6. e2e «el detalle compara la partida con tu media en el mapa» y las dos entradas de `metricas.md`.

Los 8 tests de Django y el de vitest, vistos en rojo antes del codigo. Mutaciones: sin el `exclude` caen 6, sin `map_id` 1, sin
`rondas_contables` 1. El detalle suma una consulta por la media (`test_una_consulta_mas_que_los_totales`).

**Desvios del diseno:**
- La nota sin otras partidas dice «Es tu primera partida en Bank, sin contar las excluidas: todavía no hay con qué comparar.»: sin la
  aclaracion seria falsa cuando la otra partida del mapa esta excluida.
- Las columnas se llaman «Esta» y «Media» (el titulo ya dice contra que). Con «Esta partida» y «Tu media», a 375 px la columna
  Diferencia quedaba fuera de la vista; ahora la tabla entra entera (a 360 px se desplaza 5 px).
- `frontend/e2e/partida-sin-rondas.json` suma `map_average`: `test_partida_sin_rondas.py` obliga a regenerarlo.

**Para la QA:** en `seed_demo` la diferencia de winrate da 0 en las 29 partidas (asi reparte el resultado): la resta de esa fila la
prueba vitest. El chunk inicial pasa de 204 632 a unos 205 100 bytes.

`verificar.sh`: VERDE 1018fdf78 (1642 tests backend, 597 vitest, 192 e2e).

Skills: explore-data (de turno, reserva de skillsf99: perfil de `seed_demo` partida por partida: medias de 56 o 63 rondas, ninguna bajo
15 ni con nulos, winrate siempre igual; de ahi el caso de poca muestra interceptado en el e2e y la nota para la QA).
Skills del repo: test-driven-development (rojo antes del codigo), ux-copy (notas y encabezados), modern-web-guidance (busqueda sin
guia aplicable a una tabla que reusa `DataTable`), verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (1 arreglado: la columna Diferencia cortada a 375 px; pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre 0426c021

(revisor 20261223T2302Z-r6it29) Rama fusionada con dev 4d4ed48d sin conflictos. Diff leido con `revision.md` antes que esta ficha.
**Sin hallazgos.**

- **Recuento aparte** (test temporal, no commiteado): `seed_demo` con una partida excluida; en las 29 partidas, `matches`, `rounds`, `kpr` y
  `winrate` de `map_average` dan lo mismo sumando fila por fila en Python. Al excluir otra partida de Bank la media de la ultima baja de 63 a
  56 rondas (tenia 7). Con todas las filas de jugador borradas, el detalle da 200 con conteos en 0 y cifras en `null`.
- **Mutaciones,** cuatro, todas en rojo: sin el `exclude` (6 tests), sin `map_id` (1), el rating con base propia del mapa (2) y `my_totals` con
  otra base (1, `test_los_ratings_comparten_base`).
- **Resta:** `filaNumerica` redondea antes de restar y evita el `-0`; el redondeo de «Esta» es el de las tarjetas de arriba (`toFixed`), asi las
  dos cifras de la pantalla coinciden. Exportarla no cambia a *Comparar*.
- **Criterios:** los seis tienen su test o su e2e. La nota «sin contar las excluidas» es un desvio acertado.
- **Archivos y reglas:** el diff no sale de `archivos:`; sin dependencias, migracion, POST ni red; fila y minimo en `metricas.md`; UI con tildes,
  codigo sin tildes.
- **Tabla o grafico (data-visualization):** cuatro cifras de unidades distintas no comparten eje, asi que la tabla es mejor que barras. La
  diferencia se lee por el signo y no por el color, y el tamaño de la media esta a la vista.

`verificar.sh`: VERDE 0426c021e (1651 tests backend, 605 vitest, 193 e2e). Despues solo cambio esta ficha.

Veredicto: aprobar.

Skills: data-visualization (de turno, skillsf99).
Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia de los dos ejes, sin subagente) · verificación=—

## QA

2026-12-23 sobre 8207656f (qa 20261223T2257Z-r6it28; dev 2dab3de0 fusionado sin conflictos). Los seis criterios pasan.

- **Recuento desde SQLite,** sin pasar por `totals()`: base sembrada con `factories.py`, 16 partidas (distinto largo, dos versiones de
  Bank, dos excluidas, mapa unico, media de 1, 7 y 15 rondas, una sin tu fila). `matches`, `rounds`, `winrate`, `kst_pct`, `kpr` y `rating` de
  `map_average`: 96 comparados, 0 diferencias. Ejemplo: partida 1 (Bank), 7 rondas contra 31 de 4 partidas, winrate 57 % contra
  52 %, «+5 pts» (el caso que `seed_demo` no da).
- **Bordes:** `until=foo`, `map=nada` y `side=Attack` en el detalle, 200 y la misma media (no lleva filtros); lista con `page=-1` y `limit=-1`,
  200; id inexistente, 404.
- **En Chromium,** 1280 y 375 px, seis partidas: tabla con 31 y con 15 rondas justas; nota de poca muestra (1 ronda), de primera partida y con la
  otra excluida; sin tu fila no hay panel. Consola limpia, pagina sin desborde, tambien con un nombre de mapa largo.
- **Accesibilidad:** titulo H2, tabla con `th`, sin controles nuevos, el sentido va en el signo; contraste 5,71:1 o mas. 0 Critical, 0 Major.
- **Mutacion:** el piso de 15 exclusivo (1 vitest), la resta invertida (3) y la media con las excluidas (1 de Django): todas en rojo.
- **Chunk inicial:** 206 121 bytes, menos de 1 % sobre los 204 632 que anoto el Dev.

`verificar.sh`: VERDE 8207656f6 (1651 tests backend, 605 vitest, 193 e2e).

Skills: make-interfaces-feel-better (de turno, skillsf99: numeros con `tabular-nums` y alineados, sin transiciones nuevas).
Skills del repo: validate-data (piso, denominador y sin promedio de promedios), accessibility-review, design-critique (a 1280 px la tabla de
cuatro columnas separa mucho la cifra de su etiqueta: idea a `ALCANCE.md`), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
