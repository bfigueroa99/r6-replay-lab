# 181. Cuanto ganas segun los vivos de cada equipo

estado: aprobado
candado: release 2027-01-02 04:26
rama: claude/equipo-dev/181-cuanto-ganas-segun-los-vivos
tipo: funcionalidad
epica: impacto
area: fullstack
prioridad: 2
fuente: ALCANCE.md K1 ([nomiun, flaws of win probability](https://nomiun.substack.com/p/flaws-of-win-probability))
archivos: backend/replays/analytics/metrics.py, backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_ganas_segun_vivos.py, backend/tests/test_excluir_partida.py, frontend/src/ganasSegunVivos.js, frontend/src/ganasSegunVivos.test.js, frontend/src/components/GanasSegunVivos.jsx, frontend/src/pages/Duelos.jsx, frontend/e2e/ganas-segun-vivos.spec.js, docs/metricas.md
turnos: po 20261224T0150Z-r6it42, arquitecto 20261224T0210Z-r6it43, dev 20261224T0333Z-r6it50, revisor 20270102T0404Z-r6it56, qa 20270102T0415Z-r6it58, release 20270102T0415Z-r6it58

## PR

## Que gana quien usa la app

Una tabla que dice cuantas rondas ganas cuando pasas por 5v4, 4v4, 3v4 o 2v2, por lado: si cierras las ventajas y si das vuelta las desventajas. Hoy «Ventaja numérica
tirada» solo mira las rondas en que ibas arriba y junta en «uno» un 5v4 y un 2v1, que no se juegan igual.

## Criterios de aceptacion

- [x] La API da, por estado `{tus vivos, vivos rivales}` con los dos lados mayores que 0, en cuantas rondas pasaste por ahi y cuantas ganaste, en total y por lado. Una ronda suma
      una sola vez a cada estado por el que paso. Test con una ronda contada a mano.
- [x] El recorrido del feed es el de *Ventaja numérica tirada*: `Kill`, `Death` y `PlayerLeave` restan un vivo, un teamkill tambien, y las bajas del mismo segundo se miden juntas
      salvo las del ultimo reloj. Un trade simultaneo desde 5v5 va a 4v4 y no pasa por 5v4. Test.
- [x] Una ronda sin ganador no entra. Una partida excluida tampoco (`test_excluir_partida.py`). Todos los filtros globales aplican sobre tu fila. Test.
- [x] Panel con la tabla: tus vivos por un eje, los rivales por el otro, y en cada celda el % de rondas ganadas con su cuenta. Menos de 30 rondas en la celda se avisa, no se oculta; una celda
      sin rondas lleva `—`. Se lee sin depender del color y con lector de pantalla (encabezados de fila y de columna). e2e con consola limpia.
- [x] La ayuda dice que haber pasado por un estado no es haberlo causado, y que una ronda cuenta en varias celdas: no suman el total.
- [x] Fila en `docs/metricas.md`, con la diferencia con *Ventaja numérica tirada* y con *Clutch: intentos y conversión*.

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

(dev 20261224T0333Z-r6it50; cortado el 24 por un limite de uso y terminado el 28) Como el diseno: `recorrido_de_vivos` en `metrics.py`, con `ventaja_maxima` encima; `win_by_alive`, `/api/duels/by-alive/`, el panel debajo de
*Ventaja numérica tirada* y sus dos filas en `metricas.md`. Sin migracion, `recompute` ni dependencias. `thrown_advantage` usa `_equipos_y_feeds`: mismas consultas.

- **En rojo antes:** los 20 tests nuevos y 4 de `test_excluir_partida.py`; el vitest, sin modulo. `test_ventaja_tirada.py` y `test_ventaja_tirada_en_detalle.py`, sin tocar, siguen en verde.
- **Criterios:** estados y cuentas, `test_una_ronda_contada_a_mano`, `test_junta_rondas_ganadas_y_perdidas_en_la_misma_celda` y `test_por_lado_suma_el_total`; recorrido, `RecorridoDeVivosTests` (3000 feeds al azar contra
  otra forma de contar); sin ganador, excluida y filtros, `test_sin_ganador_no_entra`, `test_una_excluida_no_entra`, `test_los_filtros_globales_aplican` y `win-by-alive` en `COMPARADAS` y `_rutas`; panel,
  `ganas-segun-vivos.spec.js` y `ganasSegunVivos.test.js`.
- **Contra un conteo aparte** en `sqlite3` puro, con 40 partidas y 360 rondas inventadas (343 con ganador y contables): los 25 estados iguales, 39 ms.
- **Mutaciones:** no separar el ultimo reloj (2 pruebas) y no exigir ganador (1) caen. Contar tambien un lado vacio no tira ninguna: la salida solo lista Ataque y Defensa, asi que ese filtro es de resguardo.
- **Encontrado por el e2e:** a 320 px la pagina se corria 44 px. Los `solo-lector` de las celdas son `position: absolute` y `.matriz-scroll` no era su contenedor, asi que no los recortaba. Va `position: relative` en linea en esa caja.
- **Desvios:** si un lado arranca sin jugadores el recorrido viene vacio, y por eso el arranque se quita con `[1:]`; un vacio no pierde nada. La ayuda del panel suma «Debajo de cada porcentaje, cuántas rondas son», porque el numero va solo a la vista.

`verificar.sh`: VERDE beb29562f (1790 tests backend, 664 vitest, 225 e2e), con dev 8a9654eb adentro; despues solo cambio esta ficha.

Skills: no aplica. Skill de turno: statistical-analysis (denominador a la vista en cada celda, `*` por celda y la nota de que las celdas no son independientes).
Skills del repo: test-driven-development (rojo arriba), systematic-debugging (el desborde: causa antes del arreglo), ux-copy (ayuda y estado vacio), modern-web-guidance (`responsive-table`: encabezados de fila y columna; las tarjetas
apiladas no sirven para una tabla de dos ejes), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

### 2027-01-02 sobre 9dfd4907 (72b1568d con dev b18b801f adentro; merge sin conflictos)

Veredicto: **aprobar**. Un hallazgo LOW, que no frena. A ciegas primero, despues la ficha.

- [bug] [LOW] frontend/src/components/GanasSegunVivos.jsx:78
  Que pasa: si en todas las rondas filtradas un equipo no tiene jugadores, el panel dice «No hay rondas con ganador con estos filtros.», y si las hay.
  Como reproducirlo: una ronda ganada con una sola fila (la tuya) da `{"rounds": 1, "states": [], "sides": [{"side": "Attack", "rounds": 1, "states": []}]}`; `tablas` devuelve `[]` y sale ese texto.
  Arreglo sugerido: con `data.rounds > 0` y sin estados, decir que ninguna ronda tuvo jugadores en los dos equipos. Ningun numero sale mal.

Comprobado en este turno:
- **`ventaja_maxima` no cambia:** la de dev contra la nueva, con 60.000 feeds al azar vistos desde los dos equipos: 0 diferencias. Ningun estado se repite dentro de una ronda.
- **Cuentas:** SQL aparte sobre 180 rondas inventadas (135 con ganador; equipos de 4 y 5): los 25 estados iguales, en rondas y en ganadas.
- **Mutaciones**, las cuatro caen: el total sumado siempre a Ataque (3 fallas), contar toda ronda como ganada (2), fijar el equipo en 0 (1) y dejar el arranque dentro de `ventaja_maxima` (6).
- **Consultas:** tres fijas, sin N+1. El plan recorre entera la tabla de jugadores por ronda, como ya hacia `thrown_advantage`, y entra por indice a los eventos y a las rondas. 7 ms con esas 180 rondas.
- **Pantalla** (Chromium, 25 celdas): a 1280, 768 y 320 px la pagina no se corre; a 320 las tres cajas son regiones con nombre distinto; consola limpia. La vista es `require_GET`.
- **Criterios:** los seis cubiertos por los tests que lista Implementacion, leidos uno por uno. La ayuda y la nota del panel dicen lo que pide el quinto, y `metricas.md` tiene las dos diferencias que pide el sexto.
- **Alcance:** el diff solo toca `archivos:`. Sin dependencias, migracion, `print` ni `console.log`. El desvio del `[1:]` es correcto: sin arranque medible, el recorrido viene vacio.

`verificar.sh`: VERDE 9dfd4907 (1803 tests backend, 664 vitest, 225 e2e); despues solo cambio esta ficha.

Skill de turno: query-discipline (numero de consultas y plan).
Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (0 arreglados; estandares e intencion en pasadas propias, sin subagente) · verificación=—

## QA

2027-01-02 sobre b2681d2c (qa 20270102T0415Z-r6it58; el codigo es el de 9dfd4907, con dev b18b801f adentro). Veredicto: **aprobado**.

Base sembrada desde `factories.py`: 33 partidas y 244 rondas al azar y a mano, equipos de 4 y 5, teamkills, abandonos, bajas del mismo segundo, victima repetida, dos
partidas excluidas, rondas sin ganador, una partida de un jugador y una ronda sin bajas. La cuenta aparte es `sqlite3` puro, sin importar la app.

| criterio | evidencia |
|---|---|
| estados por ronda y por lado | 225 rondas (113 de ataque, 112 de defensa): los 25 estados iguales a la cuenta aparte, en rondas y en ganadas, en las tres tablas |
| recorrido | partida hecha a mano: un trade del mismo segundo va de 5v5 a 4v4; un teamkill y un abandono restan; el ultimo reloj se mide de a una; la victima repetida no resta dos veces |
| sin ganador, excluidas, filtros | fuera de la cuenta; `map=border` (70) y `map=oregon` (72) iguales a la cuenta aparte |
| panel | Chromium a 1280, 768, 375 y 320 px: la pagina no se corre, consola limpia, encabezados de fila y de columna en el arbol de accesibilidad |
| ayuda y nota | las dos a la vista en los cuatro anchos |
| `metricas.md` | la fila dice el recorrido, el denominador, la muestra minima y las dos diferencias; nada de ella contradice lo medido |

- **validate-data:** 5v4 = 55 de 95 = 57,9 y 2v2 = 16 de 28 = 57,1, iguales en la API. `winrate` = ganadas / rondas en cada celda, sin promedios de promedios y cada tasa con su cuenta. Listo para mostrar.
- **Vecinos:** `/api/duels/thrown-advantage/` y el detalle de las 33 partidas, byte a byte iguales con el backend de dev sobre la misma base.
- **Bordes:** base vacia `{"rounds": 0, "states": [], "sides": []}`; `until=foo`, `since=2026-13-45`, `page=-1`, `map=&side=`, `side=Foo`, `days=-1`, `map=%00` y mapa que no existe, 200 sin trazas. 12 ms.
- **accessibility-review:** Critical 0, Major 0. Con solo el teclado a 320 px el foco llega a cada tabla (region con nombre, contorno de 2 px) y las flechas la desplazan. Contraste: 14,2:1 los
  porcentajes, 5,7:1 las cuentas, encabezados y notas.
- **Chunk inicial:** 206,7 kB en dev, 206,8 kB aca. `Duelos` pasa de 24,1 a 27,0 kB.
- **Mutaciones:** separar las bajas del mismo segundo (4 caen), avisar con 30 rondas (2), dar a los lados las celdas del total (1). Quitar el abandono de la consulta del feed solo lo notaban
  las pruebas de *Estado al morir*: se agrega `test_un_abandono_del_feed_resta_su_vivo_en_la_api`, que cae con esa mutacion.
- **El LOW de la revision:** con la partida de un solo jugador, Duelos no llega a dibujar el panel, asi que ese texto no se ve. No frena.
- **design-critique**, a `ALCANCE.md`: a 320 px, al desplazar la tabla se pierde la columna «Tus vivos»; y el Total ocupa todo el ancho y los lados no, asi que las columnas no quedan alineadas.

`verificar.sh`: VERDE b2681d2c7 (1803 tests backend, 664 vitest, 225 e2e), antes de sumar la prueba; la corrida con ella, en el PR.

Skill de turno: create-viz (skillsf99), su lista de exactitud: escalas iguales entre paneles, precision y etiquetas.
Skills del repo: validate-data, accessibility-review (Critical 0, Major 0), design-critique (2 ideas), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente: los seis criterios VERIFIED)

## Para el humano

(nada)
