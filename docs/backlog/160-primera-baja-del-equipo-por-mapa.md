# 160. Que hace tu equipo con la primera baja, por mapa

estado: aprobado
candado: release 2026-12-23T23:43Z
rama: claude/equipo-dev/160-primera-baja-del-equipo-por-mapa
tipo: funcionalidad
epica: lado-y-marcador
area: fullstack
prioridad: 3
fuente: ALCANCE.md B15
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_primera_baja.py, backend/tests/test_excluir_partida.py, frontend/src/primeraBaja.js, frontend/src/primeraBaja.test.js, frontend/src/components/PrimeraBaja.jsx, frontend/src/pages/Trends.jsx, frontend/e2e/primera-baja.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T2121Z-r6it20, dev 20261223T2137Z-r6it23, revisor 20261223T2302Z-r6it29, qa 20261223T2331Z-r6it30

## PR

## Que gana quien usa la app

Por mapa y lado, cuantas rondas gana tu equipo cuando la primera baja es suya (tuya o de un compañero) y cuantas
cuando es del rival: en que mapa convierten la ventaja y en cual la tiran o remontan. Hoy Duelos cuenta tus propias
aperturas y Tendencias dice cuando llega la primera baja, pero ninguna de las dos la parte por mapa ni muestra el
winrate segun quien la saco.

## Criterios de aceptacion

- [x] Un agregado devuelve, por version de mapa y lado, y en total por lado: `rounds`, y para «abre tu equipo» y
      «abre el rival», sus rondas, las ganadas y el winrate. La apertura es la primera baja de la ronda, la misma de
      *Duelos de apertura*. Test con una ronda que abres tu, una que abre un compañero y una que abre un rival.
- [x] Solo cuenta una primera baja entre rivales (la regla de *Operadores que te abren*): un teamkill, una muerte sin
      autor o una ronda sin bajas no van a ningun grupo y se informan aparte. Test.
- [x] Una ronda sin ganador no entra al winrate. Test.
- [x] Los filtros globales aplican sobre tu fila de la ronda (test de lado y de mapa); una partida excluida no cuenta;
      cantidad de consultas constante.
- [x] Se ve en Tendencias, junto a «Cuándo llega la apertura»: tabla con el `n` de cada winrate a la vista y aviso de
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

(dev 20261223T2137Z-r6it23, sobre dev 1b33c231) El diseno completo, sin migracion, `recompute` ni dependencias.

**Criterio -> prueba** (`tests.test_primera_baja`, 15, salvo aviso):
- Por mapa, lado y total, con quien abre: `test_abres_tu_un_companero_y_un_rival`, `test_un_grupo_sin_rondas_no_tiene_winrate_ni_aviso`,
  `test_la_primera_baja_es_la_de_menor_order`, `test_un_abandono_no_es_la_primera_baja`, `test_el_total_del_lado_suma_conteos`,
  `test_dos_versiones_del_mapa_no_se_mezclan`.
- Solo entre rivales, lo demas aparte: `test_teamkill_muerte_sin_autor_y_ronda_sin_bajas_van_aparte`, `test_el_equipo_se_lee_en_cada_ronda`,
  `test_tu_equipo_es_el_de_tu_fila`, `test_una_ronda_sin_lado_no_entra_a_nada`.
- Sin ganador: `test_una_ronda_sin_ganador_no_entra_al_winrate`.
- Filtros, excluidas y consultas: `test_filtros_de_lado_y_de_mapa`, `first-kill` en `test_excluir_partida.py`, `test_consultas_constantes` (3).
- Tendencias: `e2e/primera-baja.spec.js` (2: las dos tablas contra la API con sus `*` y `?side=Defense`; las rondas fuera de la tabla, con
  la respuesta armada a mano porque el seed no tiene ninguna) y `primeraBaja.test.js` (8). Muestra: `test_14_rondas_avisan_y_15_no`.

**Desvio.** El agregado no mira el tipo del evento: un `Death` no trae victima y ya cae en `other` como un nick sin fila. La condicion
estaba en el primer commit y ninguna prueba podia distinguirla (mutacion viva), asi que se quito.

**Rojo antes del codigo:** los 15 de Django (sin la funcion; la API en 404) y vitest sin el modulo. El e2e se escribio con el panel hecho:
no se vio en rojo. **Mutaciones,** cinco: cuatro en rojo (contar el teamkill, tu equipo fijo en 0, el aviso sobre la fila y no sobre el
grupo, sin el corte de ganador) y la del desvio.

**Contraste (validate-data):** un recuento aparte en SQL sobre `seed_demo` da lo mismo por mapa, lado y grupo: Ataque 18 y 98, Defensa 12 y
75, Club House en ataque 4 y 36. La API responde en 20 ms. **Chromium:** a 1280 px las tablas entran enteras; a 375 px se desplaza cada
tabla, con foco y nombre; contraste 5,71:1 en el `*` y las notas; consola limpia.

**Encontrado de paso, no es de esta ficha:** a 375 px Tendencias entera se desplaza 468 px de costado, con y sin este panel: la
cabecera oculta «Copiar» de Sesiones (`.solo-lector`, absoluta) se escapa de `.table-wrap`, que no es `position: relative`. Ya es
la idea T13 de `ALCANCE.md`.

`verificar.sh`: VERDE 5b00abff1 (1649 tests backend, 597 vitest, 193 e2e). Despues solo cambio esta ficha.

Skills: tech-debt (de turno, skillsf99: la condicion redundante y el desborde de arriba salieron de mirar el diff con su lista).
Skills del repo: test-driven-development (rojo, arriba), modern-web-guidance (busqueda hecha; se siguio la tabla que ya usa la app, sin
guia nueva), ux-copy (cabeceras con las palabras de la app, el pie dice por que falta una ronda), validate-data (recuento),
verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (1 arreglado: el desvio; pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision 2026-12-23 sobre bd12d678

(revisor 20261223T2302Z-r6it29) Rama fusionada con dev 4d4ed48d sin conflictos. Diff leido con `revision.md` antes que esta ficha.
**Sin hallazgos.**

- **Recuento a fuerza bruta** (test temporal, no commiteado): 200 rondas al azar con teamkills, suicidios, `Death`, `PlayerLeave`, nicks sin fila,
  `order` salteado, rondas sin ganador o sin lado, tu equipo en 0 o en 1 y tres partidas excluidas. Un reparto hecho en Python con los modelos da
  lo mismo que `first_kill_by_map` en `sides`, `maps` y `apart`, sin filtros y con `side`, `map` y los dos juntos. Los mapas suman su lado.
- **Bordes por la API:** `until=foo`, `page=-1`, `side=zzz`, `map=nada`, `since` futuro, `session=999` y un operador sin rondas dan 200; `POST`, 405.
- **Mutaciones:** tu equipo fijo en 0, teamkill contado como apertura y minimo con `<=`: las tres caen, cada una en el test que la nombra.
- **Criterios:** los cinco tienen su test. La primera baja sale de `_PRIMER_EVENTO`, el mismo evento de *Duelos de apertura*; la diferencia con
  *Primera baja tuya* esta en `metricas.md`. El desvio (no mirar el tipo) es correcto: un `Death` sin victima cae en `other`.
- **Archivos y reglas:** el diff no sale de `archivos:`; sin dependencias, migracion, POST ni red; UI con tildes, codigo sin tildes.
- **Tabla o grafico (data-visualization):** cada tasa va al lado de su `n`, el aviso es un `*` y no solo color, y las filas van de mas a menos
  rondas. Con dos tasas y dos `n` por fila, la tabla es la forma que corresponde.

`verificar.sh`: VERDE 2b933355f (1658 tests backend, 605 vitest, 194 e2e). Es un merge local con el mismo arbol que bd12d678 (`git diff` vacio); despues solo cambio esta ficha.

Veredicto: aprobar.

Skills: data-visualization (de turno, skillsf99).
Skills del repo: verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia de los dos ejes, sin subagente) · verificación=—

## QA 2026-12-23 sobre fcbfd465

(qa 20261223T2331Z-r6it30) dev 2dab3de0 fusionado sin conflictos. Los cinco criterios pasan.

- **Base sembrada con `factories.py`** (script temporal; conteos fijados a mano antes de mirar la API). `GET /api/rounds/first-kill/`:

  | fila | abre tu equipo | abre el rival |
  |---|---|---|
  | Bank (id 10), ataque | 11 de 15 = 73,3 %, sin `*` | 4 de 14 = 28,6 %, con `*` |
  | Bank (id 11), defensa, tu equipo con indice 1 | 1 de 2 = 50 % | 0 de 1 = 0 % |
  | Oregon, ataque (un abandono antes de la primera baja) | 1 de 1 = 100 % | 0 rondas: «—», sin `*` |
  | Ataque, total | 12 de 16 = 75 % (el promedio de los mapas daria 86,7) | 4 de 14 = 28,6 % |

  Aparte: 1 sin ganador, 2 sin bajas (una, la de un jugador solo) y 3 de otros (teamkill, `Death`, un nick repetido sin fila en la ronda).
  33 en la tabla + 6 aparte = las 39 rondas con lado sembradas. La partida excluida no suma.
- **Bordes,** con esa base y con una vacia: `until=foo`, `page=-1`, `side=&map=`, `side=zzz`, `map=nada`, `map=bank`, `side=Defense`,
  `session=999`, `session=abc`, `days` enorme, `since` futuro, `operator=%00`, `site=x`, `gamemode`, `ranked_only`: 32 respuestas 200, los
  filtros recortan tambien `apart`. Seis rutas vecinas, 200 en las dos bases. Ningun traceback en el log.
- **Mutaciones:** tu equipo fijo en 0, sin el corte de teamkill y sin separar `map_id`: cada una hace caer el test que la nombra.
- **Chromium,** 1280 y 375 px: las dos tablas dicen lo mismo que la API, consola limpia.
- **Peso:** chunk inicial 205,8 -> 206,0 kB (+0,1 %); el de Tendencias, 42,3 -> 45,1 kB, se baja solo al abrir la pagina.

`verificar.sh`: VERDE fcbfd4657 (1658 tests backend, 605 vitest, 194 e2e).

Skills: cazar-bugs (de turno, skillsf99: su tabla de clases de entrada armo la base de arriba: bordes, datos por otra puerta,
consistencia; ningun bug, sin tests nuevos porque los de la ficha ya fijan esas reglas).
Skills del repo: accessibility-review (0 Critical, 0 Major: contraste minimo 5,71:1; todo se alcanza con Tab, con foco de 2 px; a 375 px
cada tabla es una region con nombre; Minor, los dos «Descargar CSV» se llaman igual, como en toda pagina con varias tablas),
design-critique (el `n` queda al lado de cada tasa y el gris separa lo chico; nada que anotar), validate-data (valores de la tabla,
sin promedio de promedios ni division por cero), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, sin subagente)

## Para el humano

(nada)
