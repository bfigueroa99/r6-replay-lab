# 160. Que hace tu equipo con la primera baja, por mapa

estado: en curso 2026-12-23
candado: dev 2026-12-23T22:34Z
rama: claude/equipo-dev/160-primera-baja-del-equipo-por-mapa
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B15
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_primera_baja.py, backend/tests/test_excluir_partida.py, frontend/src/primeraBaja.js, frontend/src/primeraBaja.test.js, frontend/src/components/PrimeraBaja.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/primera-baja.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T2121Z-r6it20, dev 20261223T2137Z-r6it23

## PR

## Que gana quien usa la app

Por mapa y lado, cuantas rondas gana tu equipo cuando la primera baja es suya (tuya o de un compañero) y cuantas
cuando es del rival: en que mapa convierten la ventaja y en cual la tiran o remontan. Hoy Duelos cuenta tus propias
aperturas y Tendencias dice cuando llega la primera baja, pero ninguna de las dos la parte por mapa ni muestra el
winrate segun quien la saco.

## Criterios de aceptacion

- [ ] Un agregado devuelve, por version de mapa y lado, y en total por lado: `rounds`, y para «abre tu equipo» y
      «abre el rival», sus rondas, las ganadas y el winrate. La apertura es la primera baja de la ronda, la misma de
      *Duelos de apertura*. Test con una ronda que abres tu, una que abre un compañero y una que abre un rival.
- [ ] Solo cuenta una primera baja entre rivales (la regla de *Operadores que te abren*): un teamkill, una muerte sin
      autor o una ronda sin bajas no van a ningun grupo y se informan aparte. Test.
- [ ] Una ronda sin ganador no entra al winrate. Test.
- [ ] Los filtros globales aplican sobre tu fila de la ronda (test de lado y de mapa); una partida excluida no cuenta;
      cantidad de consultas constante.
- [ ] Se ve en Tendencias, junto a «Cuándo llega la apertura»: tabla con el `n` de cada winrate a la vista y aviso de
      muestra chica; e2e con `seed_demo` y consola limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Cruzarlo con el segundo en que llega la primera baja (la tabla que ya existe).
- Decir que compañero la saca (idea C11).
- La señal del Coach sobre el mapa donde se tira la ventaja (idea B24).

## Diseno

(arquitecto 20261223T2121Z-r6it20, sobre dev c0a4d7e9) Implementar despues de que #149 y #159 se mergeen: las dos tocan
`aggregates.py` y `views.py`, y la 159 ademas `urls.py` y `test_excluir_partida.py`. Filtros duros: pasa. Sin migracion,
`recompute`, POST, red ni dependencias. Cabe en un turno y tiene una forma obvia (la de *Por mapa y sitio*): sin arena ni consenso.

**Premisas revisadas.**
1. *No existe hoy.* `opening_timing` cuenta cuantas primeras bajas saca tu equipo por tramo de reloj, sin su winrate ni el mapa;
   `openings_by_operator` y las tarjetas de Duelos son solo tuyas.
2. *Se lee del feed, no de `opening_kill`.* La marca esta puesta tambien cuando la baja es un teamkill, que aca no cuenta.
   `_PRIMER_EVENTO` (id) y `_equipo_de("actor_id")` / `_equipo_de("target_id")` ya dan todo.
3. *Va a diferir de «Primera baja tuya»* de la tabla de arriba, que si cuenta el teamkill. Con `seed_demo` difiere mas (30 contra
   15) porque el seed pone `opening_kill` a mano y no desde sus eventos: no es un bug del agregado ni hay que tocar el seed, y el
   e2e se compara con la API, nunca con la tabla vecina.
4. *Con `seed_demo` los winrates son 100 % en ataque y 0 % en defensa* (asi reparte el resultado). El e2e fija la forma y los
   conteos; las reglas las fijan los tests de Django.

**Regla** (va a `metricas.md`). Base: tus rondas filtradas, con ganador conocido y lado. La primera baja es el primer `Kill` o
`Death` por `order`. *Abre tu equipo*: es un `Kill`, el autor esta en tu equipo (`team_index` de tu fila) y la victima en el otro.
*Abre el rival*: al reves. El equipo se lee en esa ronda: quien fue compañero ayer puede ser rival hoy. Cualquier otra ronda
queda fuera de la tabla y va a un solo cajon de `apart`, en este orden: `no_winner` (sin ganador), `no_kills` (sin eventos de
baja), `other` (teamkill, `Death`, sin autor o un nick sin fila en la ronda). Una ronda sin lado no entra a nada, como en
*Cuando llega la apertura*. `rounds` de cada fila = `team_rounds` + `rival_rounds`. Winrate de cada grupo = ganadas / rondas del
grupo, sobre conteos; el total del lado suma conteos, nunca promedia mapas.

**Muestra (statistical-analysis).** Aviso con `*` bajo 15 rondas **del grupo**, no de la fila: el winrate de «Abre tu equipo» sale
solo de esas. 15 es el minimo de Mapa; con un 70 % real son ±12 puntos de error estandar, y entre dos mapas ±17. Por eso no hay
color, delta ni «tu mejor mapa»: con 10 mapas, 2 lados y 2 grupos alguno sale extremo por azar. No se oculta ninguna fila y no
hace falta calibrar.

**API.** `GET /api/rounds/first-kill/`, con los filtros globales:
`{min_rounds: 15, sides: [fila], maps: [fila], apart: {no_winner, no_kills, other}}`. Cada fila: `side`, `rounds`, y para `team` y
`rival` las claves planas `<g>_rounds`, `<g>_won`, `<g>_winrate` (`None` sin rondas) y `<g>_low` (`0 < rondas < 15`). `maps` agrega
`slug`, `map_id` y `map` (etiqueta de version). `sides`: Attack y Defense, solo las que tienen rondas. `maps` ordenado por `rounds`
descendente, mapa y lado.

**Archivos:**
- `backend/replays/analytics/aggregates.py`: debajo de `opening_timing`, `PRIMERA_BAJA_MIN_RONDAS = 15` y
  `first_kill_by_map(**filters)`. Tres consultas fijas: (a) `base_queryset(**filters).values("round_id", "team_index", "side",
  "round__my_team_won", slug, map_id)`; (b) `Event.objects.filter(Exists(mias de esa ronda), id=_PRIMER_EVENTO)` anotado con los dos
  `_equipo_de` y `.values("round_id", "kind", autor, victima)`; (c) `etiquetas_de_mapas(slugs)`. El reparto, en Python con
  `Counter`. `Exists` y no `round_id__in`, por el tope de parametros de SQLite (como `thrown_advantage`). Probado en un spike sobre
  `seed_demo`: 203 rondas, 3 consultas, 10 ms.
- `backend/replays/views.py` y `urls.py`: vista `first_kill` junto a `lost_alive`, `path("rounds/first-kill/", ..., name="first-kill")`.
- `backend/tests/test_primera_baja.py` (nuevo) y `backend/tests/test_excluir_partida.py`: `first-kill` en `COMPARADAS` y en `_rutas`.
- `frontend/src/primeraBaja.js` + `.test.js`: `filasPrimeraBaja(filas)` (agrega `orden` y `clave`), `hayPocas(filas)` (algun
  `team_low` o `rival_low`) y `textoAparte(apart)` -> «Fuera de la tabla: 3 rondas sin bajas, 2 que abrió un teamkill o una muerte sin
  autor conocido y 1 sin ganador.» Nombra solo los que no son 0, con singular («1 ronda sin bajas»), y da `''` si no hay ninguna.
- `frontend/src/components/PrimeraBaja.jsx` (nuevo), con la estructura de `MapaYSitio.jsx`: su propio `useApi`, asi Tendencias suma
  un import y una linea y un error no tumba la pagina. Titulo «Qué hace tu equipo con la primera baja». Hint: «Tu winrate de ronda
  según qué equipo saca la primera baja, seas tú o un compañero. Quien abre suele ganar la ronda: compara un mapa con otro del mismo
  lado, no con el 50 %.» Primero la tabla por lado; debajo, `<h3>` «Por mapa» y la tabla por mapa y lado. Columnas: Mapa (solo la
  segunda), Lado (`SideChip`, `csv` con `ETIQUETAS_LADO`), Rondas, «Abre tu equipo» (`team_rounds`), «Ganas si abre tu equipo»
  (`team_winrate`), «Abre el rival» (`rival_rounds`), «Ganas si abre el rival» (`rival_winrate`). Los winrates llevan `*` atenuado
  como en `MapaYSitio`; el CSV baja el numero. Al pie: «* menos de 15 rondas: el winrate puede ser varianza.» (con `min_rounds` de
  la API) y `textoAparte`. `csvName`: `primera-baja` y `primera-baja-mapas`. Sin filas en `maps`: solo la nota «Ninguna ronda con
  una primera baja entre rivales con estos filtros.» y `textoAparte`.
- `frontend/src/pages/Trends.jsx`: `<PrimeraBaja filters={filters} />` justo despues del panel «Cuándo llega la apertura».
- `frontend/e2e/primera-baja.spec.js` (nuevo, para no pisar `humo.spec.js`, que tocan todas las ramas).
- `docs/metricas.md`: fila **Primera baja de tu equipo, por mapa** debajo de **Cuando llega la apertura**, con la regla y la diferencia
  con *Primera baja tuya*; en `## Muestra minima`, «Primera baja por mapa | 15 rondas del grupo (`PRIMERA_BAJA_MIN_RONDAS`): no se
  oculta, se avisa con * |».

**Tests (testing-strategy: las reglas en Django, los textos en vitest, la pantalla en e2e).**
- Django: `test_abres_tu_un_companero_y_un_rival` (2 y 1 rondas con su winrate); `test_teamkill_muerte_sin_autor_y_ronda_sin_bajas_van_
  aparte`, mas un `Kill` de un nick sin fila; `test_la_primera_baja_es_la_de_menor_order`; `test_el_equipo_se_lee_en_cada_ronda` (el
  mismo nick, compañero en una y rival en otra); `test_una_ronda_sin_ganador_no_entra_al_winrate`; `test_el_total_del_lado_suma_
  conteos` (dos mapas de tamaño distinto); `test_dos_versiones_del_mapa_no_se_mezclan`; `test_filtros_de_lado_y_de_mapa`;
  `test_14_rondas_avisan_y_15_no`, sobre el grupo; `test_consultas_constantes` (3 con 1 y con 4 partidas);
  `test_base_vacia` por la API (200, listas vacias).
- vitest: `textoAparte` con cero, uno, varios y singular; `hayPocas` con solo un grupo chico; lista vacia o sin datos.
- e2e «Tendencias muestra qué hace tu equipo con la primera baja»: cada fila de las dos tablas contra la API, los `*`, la suma de los
  mapas de un lado igual a su total, `?side=Defense` deja un lado solo, y consola limpia.

**Orden:** tests de Django en rojo -> agregado -> vista y ruta -> vitest -> componente -> e2e -> `metricas.md`.

**Puede romperse:** `test_excluir_partida.py` falla si la ruta queda sin clasificar (es lo que se quiere). Los e2e que buscan una tabla
o un encabezado de Tendencias sin acotar al panel pueden encontrar uno mas: correr la suite entera. A 390 px se desplaza la tabla,
no la pagina.

**Verificacion manual** (`seed_demo`, `/tendencias`): Ataque, 116 rondas, abre tu equipo 18 y el rival 98; Defensa, 87, con 12 y 75.
Club House en ataque: 40, con 4 y 36, y el primer winrate con `*`. Nada fuera de la tabla.

Skills: no aplica (tabla con precedente en el repo: `MapaYSitio.jsx`).
Skills del repo: statistical-analysis (denominador por grupo, conteos y no promedios, minimo sobre el grupo, comparaciones multiples:
sin veredicto), testing-strategy (reparto de arriba).
OMC: plan=— · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Para el humano

(nada)
