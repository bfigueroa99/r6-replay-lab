# 181. Cuanto ganas segun los vivos de cada equipo

estado: en curso 2026-12-24
candado: dev 2026-12-24 04:00 UTC
rama: claude/equipo-dev/181-cuanto-ganas-segun-los-vivos
tipo: funcionalidad
epica: impacto
area: fullstack
prioridad: 2
fuente: ALCANCE.md K1 ([nomiun, flaws of win probability](https://nomiun.substack.com/p/flaws-of-win-probability))
archivos: backend/replays/analytics/metrics.py, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_ganas_segun_vivos.py, backend/tests/test_excluir_partida.py, frontend/src/ganasSegunVivos.js, frontend/src/ganasSegunVivos.test.js, frontend/src/components/GanasSegunVivos.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/ganas-segun-vivos.spec.js, docs/metricas.md
turnos: po 20261224T0150Z-r6it42, arquitecto 20261224T0210Z-r6it43, dev 20261224T0333Z-r6it50

## PR

## Que gana quien usa la app

Una tabla que dice cuantas rondas ganas cuando pasas por 5v4, 4v4, 3v4 o 2v2, por lado: si cierras las ventajas y si das vuelta las desventajas. Hoy «Ventaja numérica
tirada» solo mira las rondas en que ibas arriba y junta en «uno» un 5v4 y un 2v1, que no se juegan igual.

## Criterios de aceptacion

- [ ] La API da, por estado `{tus vivos, vivos rivales}` con los dos lados mayores que 0, en cuantas rondas pasaste por ahi y cuantas ganaste, en total y por lado. Una ronda suma
      una sola vez a cada estado por el que paso. Test con una ronda contada a mano.
- [ ] El recorrido del feed es el de *Ventaja numérica tirada*: `Kill`, `Death` y `PlayerLeave` restan un vivo, un teamkill tambien, y las bajas del mismo segundo se miden juntas
      salvo las del ultimo reloj. Un trade simultaneo desde 5v5 va a 4v4 y no pasa por 5v4. Test.
- [ ] Una ronda sin ganador no entra. Una partida excluida tampoco (`test_excluir_partida.py`). Todos los filtros globales aplican sobre tu fila. Test.
- [ ] Panel con la tabla: tus vivos por un eje, los rivales por el otro, y en cada celda el % de rondas ganadas con su cuenta. Menos de 30 rondas en la celda se avisa, no se oculta; una celda
      sin rondas lleva `—`. Se lee sin depender del color y con lector de pantalla (encabezados de fila y de columna). e2e con consola limpia.
- [ ] La ayuda dice que haber pasado por un estado no es haberlo causado, y que una ronda cuenta en varias celdas: no suman el total.
- [ ] Fila en `docs/metricas.md`, con la diferencia con *Ventaja numérica tirada* y con *Clutch: intentos y conversión*.

## Fuera de alcance

- El peso de cada baja (K2) y el reloj (K4 y K12): salen de esta tabla, en otra ficha.
- Comparar con otros jugadores: en tus replays la fila del rival es la tuya dada vuelta (su 5v4 es tu 4v5), asi que no hay una media ajena que mostrar.
- Abrir las rondas de una celda (idea K20).

## Notas del PO

- No existe: la 116 y la 134 agrupan por estado al morir y al matar (con ventaja, en paridad, en desventaja), la 133 cuenta solo rondas con ventaja, y la 55 solo cuando quedas ultimo vivo.
- Se puede calcular al consultar, sin columna ni `recompute`: `_equipos_y_feeds` (`aggregates.py`) ya trae equipos y salidas de tus rondas. Prueba con 240 rondas inventadas de 5 contra 5, sin
  agrupar por segundo: 19 ms y los 25 estados. Mejor que comparta el recorrido con `thrown_advantage` en vez de copiarlo.
- El invariante sirve de prueba: las rondas de 5v5 son todas las que arrancaron completas y tienen ganador.
- Variante conservadora: 25 celdas es mucho para el telefono. Si no entra, una lista con los estados a un vivo de diferencia (5v4, 4v3...) y sus espejos; lo decide el Arquitecto.
- Va en Duelos, al lado de *Ventaja numérica tirada*, salvo que el Arquitecto vea mejor lugar.

## Diseno

(arquitecto 20261224T0210Z-r6it43, sobre dev 37eecd0b) Implementar despues de #169 y #175: la 175 toca `views.py` y la 169, `docs/metricas.md`. Filtros duros: pasa. Se calcula al consultar: sin
columna, migracion ni `recompute`. El recorrido y la cuenta corrieron en un spike.

**1. `metrics.recorrido_de_vivos(eventos, team_of, equipo) -> list[tuple[int, int]]`.** Los estados `(vivos de equipo, vivos rivales)` por los que paso la ronda, **con el de arranque primero** y solo
los que tienen los dos lados mayores que 0. Es el recorrido que hoy vive dentro de `ventaja_maxima`, sacado sin cambiarle nada:
- salidas = `Kill` (su `target`), `Death` y `PlayerLeave` (su `actor`); quien ya salio o no esta en `team_of` no resta;
- las salidas seguidas con el mismo `clock` dan un solo estado; sin reloj (0 o ausente) y con el ultimo reloj del feed, uno cada una. El ultimo reloj se busca entre **todas** las salidas del feed,
  tambien las que no restan.

`ventaja_maxima` pasa a ser el maximo de `mios - rivales` sobre esa lista **sin el estado de arranque**, y `None` si no queda ninguno. Quitar el arranque comparando con el tamano de los equipos, no
con `[1:]` a ciegas: si un lado arranca en 0, el arranque no esta en la lista. Spike: 100.000 feeds al azar (equipos de 0 a 6, relojes en 0 o ausentes, nicks ajenos, teamkills, abandonos), **0
diferencias** con la `ventaja_maxima` de hoy; la lista del rival es la mia dada vuelta, y ningun estado se repite dentro de una ronda. Los docstrings de hoy explican el porque: se mudan, no se pierden.

**2. `aggregates.win_by_alive(**filters)`.**
- `_equipos_y_feeds` suma `clock` a cada evento, y `thrown_advantage` deja su copia de las dos consultas y la usa: mismas consultas, un solo lugar.
- Filas: `base_queryset(**filters)` con `round__my_team_won` no nulo. Por cada estado de la ronda, una ronda mas y, si la ganaste, una ganada; en el total y en el lado de tu fila. Una fila sin lado va
  solo al total. Una ronda sin salidas cuenta en su estado de arranque.
- Salida: `{"rounds": n, "states": [...], "sides": [{"side": "Attack", "rounds": n, "states": [...]}, ...]}`. Cada estado: `{"allies", "enemies", "rounds", "won", "winrate"}`, con `_pct`, ordenados por `allies` y
  `enemies` de mayor a menor. Un lado sin rondas no va. `rounds` son rondas distintas, no la suma de los estados.
- Ruta `GET /api/duels/by-alive/`, nombre `win-by-alive`, vista de una linea como `thrown_advantage`.
- Costo medido: 911 rondas y 4.762 eventos, 51 ms.

**3. Que numero es** (skill statistical-analysis). % = rondas ganadas que pasaron por el estado / rondas con ganador que pasaron por el estado. Denominador propio de cada celda y visible en ella; nada se
promedia entre celdas ni entre lados. Con 30 rondas el margen es de unos 18 puntos para cada lado: por eso `*` y nota por debajo de `MUESTRA_CORTE`, y ninguna celda se pinta de verde o rojo. Las celdas
no se suman: una misma ronda esta en varias, y por lo mismo dos celdas vecinas no son muestras independientes.

**4. Panel `GanasSegunVivos.jsx`**, «Cuánto ganas según los vivos», en Duelos **debajo de** «Ventaja numérica tirada», con su propia consulta. Ayuda del panel: «De las rondas que pasaron por cada
situación, cuántas ganaste.»
- Tres tablas con titulo `h3`: Total, y Ataque y Defensa una al lado de la otra si entran (`display: flex; flex-wrap: wrap`, en linea: no tocar `styles.css`, que esta en la 174 y la 177). Un lado que no viene no se dibuja.
  Sin botones ni estado propio: comparar los lados es lo que se vino a mirar.
- Marcado de `MatrizDuelos.jsx`: `.matriz-scroll` con `useTablaDesplazable` y `atributosDeRegion`, `table.matriz`, `th scope="col"` y `th scope="row"`. La esquina dice «Tus vivos»; las columnas, «vs 5» a «vs 1»; las filas, 5 a 1.
  Filas y columnas van del maximo presente en el **total** (si alguna ronda tiene mas de 5, crece) hasta 1, las mismas en las tres tablas.
- Celda: `52%` y debajo, en `<small>`, `120 rondas` en un `solo-lector` con el numero solo a la vista. Menos de 30: `52%*`. Sin rondas: `—` con `solo-lector` «sin rondas».
- **Decidido: la matriz entera tambien en el telefono**, no la lista corta. Medido con el CSS de hoy: la tabla mide 472 px; a 320 px se desplaza dentro de su caja (254 px) y la pagina no se corre. La lista perderia los 3v5 y
  los 2v4, que son los que dicen si das vuelta algo.
- Debajo, siempre: «Haber pasado por una situación no es haberla causado, y una misma ronda cuenta en todas las situaciones por las que pasó: las celdas no se suman.» Si alguna celda lleva `*`: «* Menos de 30 rondas: puede ser
  varianza.» Sin rondas: «No hay rondas con ganador con estos filtros.»
- `ganasSegunVivos.js`, puro: `ejes(states)`, `tabla(states, ejes)` y `hayPocaMuestra(...)`.

**5. `docs/metricas.md`**, bajo *Ventaja numérica tirada*, y su linea en la tabla de muestras minimas. Tiene que decir: el recorrido es el mismo; **el estado de arranque si cuenta aqui** (un 5v4 de entrada es un 5v4), y alli no; alli
cada ronda entra una vez, por su ventaja maxima, y aqui en cada estado; y las celdas con 1 vivo tuyo **no** son *Clutch: intentos y conversión*, que mira cuando quedaste **tu** solo: aqui el ultimo puede
ser un compañero, y un 1v3 que pasa a 1v2 suma en las dos.

**Tests** (rojo primero):
- `test_ganas_segun_vivos.py`. Recorrido (`SimpleTestCase`): `test_el_arranque_es_el_primer_estado`, `test_un_trade_del_mismo_segundo_salta_el_5v4`, `test_el_ultimo_reloj_se_mide_de_a_una`,
  `test_un_teamkill_y_un_abandono_restan_su_vivo`, `test_la_victima_repetida_no_resta_dos_veces`, `test_termina_cuando_un_lado_queda_sin_vivos`,
  `test_la_ventaja_maxima_es_el_maximo_del_recorrido_sin_el_arranque` (feeds al azar con semilla fija, contra una cuenta por fuerza bruta escrita en el test).
  Agregado: `test_una_ronda_contada_a_mano` (5v5, 4v5, 4v4, 4v3: cuatro estados, una ronda en cada uno), `test_por_lado_suma_el_total`, `test_una_fila_sin_lado_solo_va_al_total`, `test_sin_ganador_no_entra`,
  `test_todas_las_rondas_completas_pasan_por_5v5`, `test_los_filtros_globales_aplican`, `test_consultas_constantes` (con 1 y con 20 rondas).
- `test_excluir_partida.py`: `win-by-alive` en `COMPARADAS` y en `_rutas`.
- `test_ventaja_tirada.py` y `test_ventaja_tirada_en_detalle.py` **no se tocan**: son la red del cambio de `ventaja_maxima`.
- `ganasSegunVivos.test.js`: ejes con huecos y con 6 vivos; celda vacia; `*` en 29 y no en 30.
- `ganas-segun-vivos.spec.js`, con `vigilarConsola`: las celdas del Total coinciden con la API; encabezados de fila y de columna por rol; a 320 px la pagina no se corre y la tabla es una `region` enfocable; con un mapa que no existe, la
  nota de sin rondas. Los equipos de `seed_demo` no son de 5 (casi todo es 3v3 y 4v3): no esperar 5v5 en el e2e.

**Orden:** tests del recorrido -> `recorrido_de_vivos` y `ventaja_maxima` sobre el -> `_equipos_y_feeds` con `clock` -> agregado, vista y ruta -> `metricas.md` -> JS puro -> panel -> e2e.

**Puede romperse:** `max_advantage` del detalle de partida, que usa la misma `ventaja_maxima`; lo cubren sus tests. La 177 (linea de vivos) repite este recorrido en el frontend con sus propios casos y no cambia.

**Tamano:** unas 350 lineas con tests. Cabe en un turno.

**Verificacion manual (PC):** en Duelos, sin filtros, la celda 5 contra «vs 5» tiene que traer casi todas tus rondas: las que faltan arrancaron incompletas o no tienen ganador.

Skills: no aplica (el repo ya resuelve el recorrido y la matriz). Skills del repo: statistical-analysis (punto 3), testing-strategy (la regla en Django, los textos en vitest, la pantalla en el e2e).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Para el humano

(nada)
