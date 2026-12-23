# 149. CSV de tus rondas, un jugador por fila

estado: propuesto
candado: arquitecto 2026-12-23T19:52Z
rama: -
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: ALCANCE.md H2
archivos: -
turnos: po 20261207T1839Z-sf5dbine

## PR

## Que gana quien usa la app

Hoy el CSV solo baja agregados ya cocinados (por mapa, por operador, por
partida); para mirar algo que la app no calcula hay que abrir la base con una
consola. Con esto se baja, con los filtros de siempre, una fila por jugador y
por ronda de tus rondas (los diez de cada ronda, tu fila marcada) para
analizarlo en una planilla o con pandas.

## Criterios de aceptacion

- [ ] `/api/export/?table=round_players` lista la tabla nueva en `tables` y
      baja un CSV con una fila por `RoundPlayer` de las rondas en que jugaste
      que pasan los filtros globales (los mismos de `base_queryset`): tu fila
      y las de los otros nueve jugadores de esa ronda. Test Django con una
      partida de dos rondas de 3 jugadores -> 6 filas.
- [ ] Columnas fijas e identificatorias primero: partida (`match_id`,
      `played_at`, mapa con version, `match_type`), `round_number` (base 1,
      como la UI), `side`, `username`, `player_id`, `is_me`, equipo propio o
      rival, `won`, `operator`, `spawn`, `kills`, `died`, `headshots`,
      `opening_kill`, `opening_death`, `trade_kills`, `was_traded`,
      `survived`, `kst`, `one_vx`, `clutch_vs`, `death_elapsed`. Sin
      `assists` ni `score` (el `.rec` ya no los atribuye,
      `docs/formato-rec.md`). Test que fija la cabecera.
- [ ] Una partida excluida no aparece (regla de `CLAUDE.md`: la tabla sale de
      `rondas_contables()`), y la ruta queda cubierta por
      `test_excluir_partida.py` como el resto de los CSV.
- [ ] Consultas constantes: `assertNumQueries` igual con 1 y con 10 rondas.
- [ ] En Datos, un enlace "Descargar tus rondas (CSV)" que apunta a
      `/api/export/?table=round_players` con los filtros globales puestos, y
      su ayuda dice que trae una fila por jugador y ronda; e2e que lo
      encuentra, su `href` y que la respuesta es `text/csv` con la cabecera
      esperada sobre `seed_demo`.
- [ ] Fila en `docs/metricas.md` (o en la seccion de exportacion, si existe)
      que dice que trae cada columna y que no trae.

## Fuera de alcance

- El feed de bajas evento por evento (idea H15).
- Exportar una sola partida desde su detalle (idea H16, tramo siguiente).
- Cambiar el boton de CSV de las tablas de la UI (punto y coma, Excel):
  este es el camino de scripting de `export.py`, CSV estandar.
- Columnas que el `.rec` no trae (dano, armas, coordenadas, asistencias).

## Para el humano

(nada)
