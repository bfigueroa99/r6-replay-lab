# 165. Esta partida contra tu media en ese mapa

estado: en curso 2026-12-23
candado: dev 2026-12-23T22:34Z
rama: claude/equipo-dev/165-esta-partida-contra-tu-media-del-mapa
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 3
fuente: ALCANCE.md E17
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_media_del_mapa.py, backend/tests/test_excluir_partida.py, frontend/src/compararPartidas.js, frontend/src/mediaDelMapa.js, frontend/src/mediaDelMapa.test.js, frontend/src/pages/MatchDetail.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2215Z-r6it25

## PR

## Que gana quien usa la app

En el detalle de una partida, junto a tus numeros, cuanto quedaste por encima o por debajo de lo que haces siempre en ese
mapa. Responde si jugaste bien o si solo ganaron, sin abrir otra pagina ni restar de cabeza.

## Criterios de aceptacion

- [ ] `/api/matches/<id>/` trae tu media en el mismo mapa y version (`map_slug` y `map_id`), **sin contar esa partida**:
      rondas, partidas, winrate de rondas, KPR, KST y rating. Test que falla si la propia partida entra en la media.
- [ ] Las partidas excluidas no entran en la media. El detalle de una partida excluida se sigue viendo, comparado contra
      las que si cuentan. Test.
- [ ] Dos versiones del mismo mapa no se mezclan. Test.
- [ ] Se ve la diferencia de esas cuatro cifras contra la media, con signo y unidad (puntos en los porcentajes) y con las
      rondas de la media a la vista. El sentido se lee sin depender del color.
- [ ] Con menos de 15 rondas en el resto del mapa (el minimo de Mapa de `metricas.md`) no se muestra la diferencia, y una
      nota dice cuantas rondas hay. Sin ninguna otra partida en el mapa, la nota dice que es la primera.
- [ ] e2e en el detalle con `seed_demo` y consola limpia. Fila en `docs/metricas.md`: dice que una sola partida es muestra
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

## Revision

## QA

## Para el humano

(nada)
