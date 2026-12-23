# 165. Esta partida contra tu media en ese mapa

estado: entregado
candado: -
rama: claude/equipo-dev/165-esta-partida-contra-tu-media-del-mapa
tipo: funcionalidad
epica: progreso
area: fullstack
prioridad: 3
fuente: ALCANCE.md E17
archivos: frontend/e2e/partida-sin-rondas.json, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_media_del_mapa.py, backend/tests/test_excluir_partida.py, frontend/src/compararPartidas.js, frontend/src/mediaDelMapa.js, frontend/src/mediaDelMapa.test.js, frontend/src/pages/MatchDetail.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261223T2123Z-r6it21, arquitecto 20261223T2112Z-r6it19, dev 20261223T2215Z-r6it25, revisor 20261223T2302Z-r6it29, qa 20261223T2257Z-r6it28, release 20261223T2257Z-r6it28

## PR

`[equipo-dev][fullstack] Tu partida contra tu media en ese mapa`. Panel nuevo en el detalle de una partida; clave `map_average` en
`/api/matches/<id>/`. Sin migracion ni `recompute`. Como probarlo: `seed_demo`, `runserver`, abrir la partida mas nueva. La corrida de
`check.sh` sobre el commit de entrega, en el PR.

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

## Diseno

(arquitecto 20261223T2112Z-r6it19) Media = `totals()` sobre `rondas_contables()` con el `map_slug` y el `map_id` de la partida, sin ella: rondas
juntas, no promedio de partidas. Los dos ratings comparten `rating_baseline()`. En unas 7 rondas el azar mueve el winrate unos 19
puntos: la diferencia describe la partida, va sin color, y el piso de 15 rondas es de la media. Tabla de *Comparar* reusada.
Skills del repo: statistical-analysis, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T2215Z-r6it25) `media_del_mapa`, `mediaDelMapa.js` y el panel «Contra tu media en <mapa>». Tests: `test_media_del_mapa.py` (8),
`mediaDelMapa.test.js` (8) y el e2e «el detalle compara la partida con tu media en el mapa».
**Desvios:** la nota sin otras partidas aclara «sin contar las excluidas»; las columnas se llaman «Esta» y «Media» para caber a 375 px;
`partida-sin-rondas.json` suma `map_average`. En `seed_demo` la diferencia de winrate siempre da 0.
Skills: explore-data. Skills del repo: test-driven-development, ux-copy, modern-web-guidance, verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (1 arreglado; pasada propia, sin subagente) · verificación=—

## Revision

2026-12-23 sobre 0426c021 (revisor 20261223T2302Z-r6it29). Sin hallazgos: recuento en las 29 partidas de `seed_demo` y cuatro mutaciones en
rojo. Veredicto: aprobar. Detalle en `git log`.
Skills: data-visualization.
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
