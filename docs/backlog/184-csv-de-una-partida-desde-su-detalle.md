# 184. Bajar una sola partida en CSV

estado: disenado
candado: -
rama: -
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: ALCANCE.md H16
archivos: backend/replays/analytics/aggregates.py, backend/replays/export.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_csv_de_partida.py, frontend/src/pages/MatchDetail.jsx, frontend/e2e/csv-de-partida.spec.js, docs/metricas.md
turnos: po 20261224T0252Z-r6it48, arquitecto 20261224T2219Z-r6v01

## PR

## Que gana quien usa la app

Desde el detalle de una partida, un boton baja un CSV con los diez jugadores de cada ronda de **esa** partida, para mandarselo a un coach o a un compañero. Hoy hay que ir a Datos, bajar todo el
historial y recortarlo en la planilla.

## Criterios de aceptacion

- [ ] En el detalle, «Descargar CSV de la partida» baja una fila por jugador y ronda con las mismas columnas, el mismo orden y los mismos nombres que «Descargar tus rondas (CSV)» de Datos. Test que
      compara las filas con las de esa partida en el archivo completo.
- [ ] El nombre del archivo dice el mapa y la fecha de la partida. e2e que lo baja.
- [ ] Una partida excluida de los agregados tambien se puede bajar desde su detalle (la pagina ya la muestra completa) y sigue sin entrar en el archivo de Datos. Test de las dos cosas.
- [ ] Un nick que empieza con `=`, `+`, `-` o `@` sale con el apostrofo, como en Datos. Test.
- [ ] Una partida que no existe da 404 y un id que no es numero no da 500. Una partida sin rondas no muestra el boton.

## Fuera de alcance

- El feed de bajas (idea H15) y la matriz de duelos (idea H5).
- Un .zip con los `.rec` (idea H9).

## Notas del PO

- Verificado en dev f1d7104c: `round_players` (`aggregates.py`) parte de `base_queryset`, que deja afuera las excluidas: para una sola partida hace falta otra entrada, sin duplicar las columnas. Ojo con
  `CLAUDE.md`: una excluida no cuenta en ningun agregado; esto no es un agregado, es la partida que se esta mirando.
- La 149 ya resolvio el formato para Excel en español y la descarga dentro de la app de escritorio: usar lo mismo.

## Diseno

(arquitecto 20261224T2219Z-r6v01, sobre dev e233e4e6) Implementar despues de #173, #177, #180 y #181: tocan `MatchDetail.jsx`, `aggregates.py`, `views.py` o `urls.py`. Filtros duros: pasa (sin
migracion, red, POST ni numeros nuevos). Una forma obvia.

**Backend.**
- `aggregates.py`: el cuerpo de `round_players` pasa a `_filas_por_jugador(rondas)`, que recibe el queryset de `round_id`. Quedan dos entradas de una linea: `round_players(**filters)` (igual que hoy) y
  `match_round_players(match_id)`, con todas las rondas de esa partida. La segunda no pasa por `base_queryset` a proposito: no es un agregado, y por eso trae una excluida. Decirlo en su docstring.
- Una ronda sin fila tuya (un import sin `recordingProfileID`) no sale en el archivo de Datos y aca si: `mi_equipo` viene `None` y hoy los diez dirian «rival». En ese caso `team` va vacio.
- `export.py`: `_round_players` y la nueva `partida(match_id)` comparten el apostrofo de `_sin_formula`. No entra en `TABLES`: `/api/export/` son tablas con filtros, y `test_excluir_partida.py` exige que
  ninguna cambie con una excluida.
- `views.py` y `urls.py`: `matches/<int:pk>/csv/`, `match_csv`, `@require_GET`. 404 con el mismo JSON que `match_detail` si no existe. Mismas columnas (`COLUMNAS_POR_JUGADOR`) y mismo formato que
  Datos (coma, punto decimal, sin BOM). Nombre: `r6-partida-<map_slug>-<AAAAMMDD de played_at>.csv`; el slug es ASCII, no hay que escapar la cabecera. Un id que no es numero no calza en la ruta: 404.

**Frontend** (`MatchDetail.jsx`): `<a className="btn small" href={`/api/matches/${match.id}/csv/`} download>Descargar CSV de la partida</a>` despues de «Copiar resumen». Es un enlace y no un `fetch`, igual
que en Datos: asi la app de escritorio abre su dialogo de guardar. Con `rounds.length === 0` no se pinta.

**Tests (testing-strategy: el archivo en Django, el boton en e2e).** `test_csv_de_partida.py`:
- `test_son_las_filas_de_esa_partida_en_el_archivo_completo`: con dos partidas, las lineas de `/api/export/?table=round_players` de ese `match_id` son iguales, en el mismo orden y con la misma cabecera.
- `test_una_excluida_se_baja_y_sigue_fuera_del_archivo_de_datos`; `test_un_nick_con_formula_sale_con_apostrofo` (`subTest` con `=`, `+`, `-` y `@`).
- `test_sin_tu_fila_el_equipo_va_vacio`; `test_el_nombre_dice_mapa_y_fecha`.
- `test_una_que_no_existe_da_404` (tambien con un id de 20 digitos); `test_un_id_que_no_es_numero_da_404`; `test_post_da_405`.
- `test_excluir_partida.py`: si su control de rutas sin clasificar la pide, va con las de partida (como `match-detail`), no con los agregados.
- e2e `csv-de-partida.spec.js`: el clic baja el archivo con ese nombre y no sale de la pagina; el numero de filas es 10 por ronda; con `partida-sin-rondas.json` no hay boton. Consola limpia.

**`docs/metricas.md`**: la fila **Tus rondas en CSV** suma que el detalle baja las de una sola partida, tambien si esta excluida.

**Orden:** separar `_filas_por_jugador` con los tests de hoy en verde -> tests nuevos en rojo -> export, vista y ruta -> boton -> e2e -> `metricas.md`.

**Puede romperse:** la cabecera del detalle suma un boton: mirar que en 320 px siga envolviendo (`detalle-ronda-movil.spec.js`, `objetivos-de-toque.spec.js`).

**Verificacion manual:** abrir el archivo en una planilla junto al de Datos filtrado por `match_id`. En el PC, el boton dentro de la app de escritorio.

Skills: no aplica. Skills del repo: testing-strategy (arriba). OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
