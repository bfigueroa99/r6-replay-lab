# 159. Buscar rondas de un tipo entre todas tus partidas

estado: aprobado
candado: release 2026-12-23T21:40Z
rama: claude/equipo-dev/159-buscador-de-rondas
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 2
fuente: ALCANCE.md F1 (primer tramo); `replica/features.csv`, «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_buscador_rondas.py, backend/tests/test_excluir_partida.py, frontend/src/App.jsx, frontend/src/api.js, frontend/src/styles.css, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/filtrosUrl.js, frontend/src/filtrosUrl.test.js, frontend/src/titulo.js, frontend/src/titulo.test.js, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/e2e/buscador-rondas.spec.js, frontend/e2e/humo.spec.js, frontend/e2e/navegacion-movil.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T1800Z-r6it09, dev 20261223T1906Z-r6it12, revisor 20261223T1957Z-r6it15, dev 20261223T2018Z-r6it17, revisor 20261223T2027Z-r6it18, qa 20261223T2127Z-r6it22, release 20261223T2127Z-r6it22

## PR

## Que gana quien usa la app

Una pagina que junta, con los filtros de siempre, todas tus rondas de un tipo (clutches perdidos, aperturas perdidas
sin trade, 3 bajas o mas) y abre cada una en el detalle de su partida: elegir que revisar sin entrar partida por
partida. Hoy la app dice cuantas son, pero casi nunca cuales. Es el primer tramo; el siguiente es recorrerlas una tras
otra desde el detalle (F32).

## Criterios de aceptacion

- [x] Pagina nueva `/rondas`, en el menu y enlazada desde Partidas, con la barra de filtros global completa y un
      selector «Tipo de ronda»: todas; ganaste un 1vX (`one_vx > 0`); perdiste un 1vX (`clutch_vs > 0` y ronda perdida);
      ganaste la apertura (`opening_kill`); perdiste la apertura (`opening_death`); perdiste la apertura sin trade
      (ademas `was_traded` falso); moriste sin trade (`untraded_death`); 3 bajas o mas (`kills >= 3`); y perdiste vivo
      (`survived` y `my_team_won` falso). El tipo elegido va en la URL y un valor desconocido se lee como «todas».
- [x] Un selector de resultado de la ronda (todas, ganadas, perdidas). Arriba de la lista, cuantas rondas son y tu
      winrate en ellas, sobre las que tienen ganador. Test con una ronda sin ganador: suma al total y no al winrate.
- [x] Endpoint GET nuevo, paginado (50 por pagina, mismo contrato `total`/`limit`/`offset` que `/api/matches/`), de la
      ronda mas nueva a la mas vieja: fecha, mapa con su version, numero de ronda, lado, sitio, operador, bajas, si
      moriste y resultado. Test por cada tipo, con una ronda que entra y otra que no.
- [x] Cada fila lleva a `/partidas/<id>` parada en esa ronda (el ancla que ya usan las listas de Tendencias). e2e con
      `seed_demo`: elegir un tipo, ver la cantidad de la API, abrir la primera y llegar a esa ronda; consola limpia.
- [x] Una partida excluida no aparece ni cuenta (la ruta entra a `COMPARADAS` de `test_excluir_partida.py`), y la
      cantidad de consultas no depende de cuantas rondas haya (`assertNumQueries`).
- [x] Los tipos usan las definiciones que ya estan en `docs/metricas.md`; se agrega la fila del buscador, que dice de
      que metrica sale cada uno.

## Fuera de alcance

- Combinar dos tipos a la vez, o buscar por composicion de operadores (la ampliacion de F1).
- Pasar a la siguiente ronda de la lista desde el detalle (F32).
- Guardar busquedas o marcar rondas como vistas (necesita POST; es F2).
- Reemplazar las listas cortas que ya tienen Tendencias, Duelos y Compañeros.

## Diseno

(arquitecto 20261223T1800Z-r6it09, sobre dev ef0fb04b) Filtros duros: pasa (todo sale de columnas ya guardadas de
`RoundPlayer`, `Round` y `Match`; GET, sin red, dependencias, migracion ni `recompute`). Una sola forma obvia, salvo
donde vive el tipo en la URL, que se decide abajo.

**Premisas revisadas.**
1. *El tipo no puede ir como `?tipo=`.* El efecto de `App.jsx` reescribe la query con las claves de `CLAVES_DE_URL` y
   borra el resto; sumarlo ahi lo mandaria a todas las paginas y a todas las llamadas de la API. Va como segmento:
   `/rondas` (todas) y `/rondas/<tipo>`, p. ej. `/rondas/apertura-perdida?side=Attack`. Desconocido = todas.
2. *La etiqueta del mapa* sale de `_etiquetar_corte` y no de `_etiquetar`: la segunda decide el «(id N)» segun las filas
   que recibe, y el mismo mapa cambiaria de nombre entre la pagina 1 y la 2.
3. *`Round.number` es 0-based* (la R1 de la UI es el 0). El enlace se arma con `enlaceDeRonda` de `perdidasVivo.js`
   (`/partidas/<id>#ronda-N`), no a mano.
4. En `seed_demo` «3 bajas o mas» da 0 rondas: el e2e usa otro tipo, y ese sirve para ver el estado vacio.

**Tipos** (el mismo texto en la URL y en `kind`; cada uno sobre tu fila de la ronda):

| `kind` | Etiqueta | Condicion |
|---|---|---|
| `clutch-ganado` | Ganaste un 1vX | `one_vx > 0` |
| `clutch-perdido` | Perdiste un 1vX | `clutch_vs > 0` y `my_team_won` falso |
| `apertura-ganada` | Ganaste la apertura | `opening_kill` |
| `apertura-perdida` | Perdiste la apertura | `opening_death` |
| `apertura-sin-trade` | Perdiste la apertura sin trade | `opening_death` y `was_traded` falso |
| `muerte-sin-trade` | Moriste sin trade | `untraded_death` |
| `tres-bajas` | 3 bajas o más | `kills >= 3` |
| `perdida-vivo` | Perdiste vivo | `survived` y `my_team_won` falso |

**Denominador (statistical-analysis).** Winrate = ganadas / rondas con ganador (`my_team_won` no nulo); las sin ganador
suman a `total` y la UI dice cuantas son si las hay. El winrate es nulo sin rondas con ganador. No se muestra cuando la
respuesta esta dentro de la definicion: los tipos `clutch-perdido` y `perdida-vivo` (siempre 0%), y con resultado
ganadas o perdidas (100% o 0%). Tampoco se compara con tu promedio: el tipo esta elegido por lo que paso en la ronda.
Con menos de 30 rondas con ganador (`MUESTRA_CORTE`) lleva el aviso «pocas rondas», como los otros cortes de rondas.

**Consultas (spike sobre `seed_demo`, 29 partidas y 203 rondas).** Tres, fijas: el `aggregate` de `total`, `decided` y
`won`; la pagina; y `etiquetas_de_mapas`. Dos si la pagina sale vacia. Numeros del spike, sin filtros, para contrastar:
todas 203 (116 ganadas), `clutch-ganado` 2, `clutch-perdido` 8, `apertura-ganada` 15 (9), `apertura-perdida` 27 (13),
`apertura-sin-trade` 27 (13), `muerte-sin-trade` 160 (90), `tres-bajas` 0, `perdida-vivo` 12. El plan recorre
`replays_roundplayer` y ordena en memoria; no se agrega indice (seria una migracion, y son las filas de una persona).

**Archivos:**
- `aggregates.py`, debajo de `lost_alive`: `TIPOS_DE_RONDA` (dict `kind` -> `Q`) y
  `find_rounds(kind=None, result=None, limit=50, offset=0, **filters)`, sobre `base_queryset(**filters)` (ya deja fuera
  las excluidas). `result`: `ganada` / `perdida`; otro valor, todas. Orden `-round__match__played_at`,
  `-round__match_id`, `-round__number`. Devuelve `{"total", "limit", "offset", "decided", "won", "winrate", "rounds":
  [{"match_id", "number", "played_at", "slug", "map_id", "map", "side", "site", "operator", "kills", "died", "won"}]}`.
- `views.py`: `round_search`, con `limit` y `offset` leidos por `_int_param` igual que `match_list` (50, tope 200);
  `urls.py`: `rounds/`, nombre `round-search`.
- `tests/test_excluir_partida.py`: `round-search` en `COMPARADAS` y su ruta en `_rutas()`.
- `tests/test_buscador_rondas.py` (testing-strategy: la regla en el agregado, el contrato en la API, un e2e):
  un test por tipo con una ronda que entra y otra que no (en los de dos condiciones, la que falla es la segunda:
  apertura perdida **con** trade, 1vX **ganado**, vivo en una **ganada**); `test_tipo_desconocido_son_todas`;
  `test_sin_ganador_suma_al_total_y_no_al_winrate`; `test_resultado_ganada_y_perdida_dejan_fuera_la_sin_ganador`;
  `test_orden_de_la_mas_nueva_a_la_mas_vieja` (dos partidas con la misma `played_at`); `test_paginas_sin_repetir_ni_
  saltar`; `test_offset_pasado_el_final_da_lista_vacia_y_el_total`; `test_los_filtros_globales_aplican` (lado, sitio y
  sesion); `test_dos_versiones_del_mapa_se_llaman_igual_en_cada_pagina`; `test_excluida_no_cuenta`;
  `test_consultas_constantes` (`assertNumQueries(3)` con 1 y con 12 partidas); `test_api` (claves, `limit=abc`, 200).
- `frontend/src/buscadorRondas.js` + `.test.js`: `TIPOS` (lista en el orden de la tabla), `tipoDeRuta(param)` ->
  tipo valido o `''`, `rutaDeTipo(tipo)`, `muestraWinrate(tipo, resultado)`, `resumen(data, tipo, resultado)` (texto,
  con singular y con las sin ganador).
- `frontend/src/pages/Rondas.jsx`, perezosa como las demas; rutas `/rondas` y `/rondas/:tipo` en `App.jsx` y entrada
  «Rondas» en `LINKS`, despues de Partidas. `Filters` con `showSite` y `showSession`; dos `<select>` con su etiqueta.
  Cambiar de tipo es `navigate(conFiltros(rutaDeTipo(tipo), filters))`; el resultado es estado local, como en
  `Matches.jsx` (`hayExtra`; «Limpiar» borra los dos). Cambiar tipo, resultado o filtros vuelve a la primera pagina
  (`offsetVigente` y la clave de filtros de `partidas.js`). Tabla con el componente comun, sin orden por columna: hay
  paginas y ordenaria solo la visible. La fecha es el enlace, y su texto accesible nombra partida y ronda. Vacios: sin
  datos, el `EmptyState` de siempre; con filtros, «Ninguna ronda de este tipo con estos filtros.».
- `filtrosUrl.js`: `usaFiltros` acepta `/rondas` y `/rondas/<x>`, y sigue sin aceptar `/partidas/12`; `titulo.js`:
  `/rondas` y `/^\/rondas\/[^/]+$/` -> «Rondas»; `api.js`: la llamada nueva; `Matches.jsx`: enlace «Buscar rondas» en la
  cabecera, con `conFiltros`. Casos nuevos en `filtrosUrl.test.js` y `titulo.test.js`.
- e2e: `buscador-rondas.spec.js` (elegir «Perdiste la apertura», ver el total de la API, recargar y que el tipo siga,
  abrir la primera y llegar a su ronda, consola limpia; un tipo inventado muestra todas); `humo.spec.js` (`PAGINAS`);
  `navegacion-movil.spec.js` cuenta 10 enlaces en dos sitios y pasan a 11. Mirar la barra a 1280 y a 1024 px con once
  secciones, y la tabla a 375 px con teclado.
- `docs/metricas.md`: fila **Buscador de rondas**, con cada tipo, la metrica de la que sale (*Muerte sin trade*,
  *Clutch*, *1vX*, *Rondas perdidas sobreviviendo*...) y el denominador del winrate.

**Riesgos.** 144, 145 y 146 tocan `aggregates.py`, `views.py`, `urls.py`, `test_excluir_partida.py`, `humo.spec.js` y
`metricas.md`: conflicto de contexto, no de logica (se conservan las dos partes). «Perdiste vivo» cuenta a quien se fue
sin caer, igual que la ficha 162 lo documenta. Sin las opciones de F32 el detalle vuelve con el «atras» del navegador, y
tipo y filtros siguen en la URL; el resultado y la pagina se pierden (aceptado en este tramo).

Skills: no aplica (precedente `lost_alive` y el listado de Partidas).
Skills del repo: statistical-analysis (el winrate que se esconde cuando lo fija la definicion), testing-strategy (que
se prueba en cada capa)
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261223T1906Z-r6it12, sobre dev ef0fb04b) El diseno completo: `TIPOS_DE_RONDA` y `find_rounds` debajo de `lost_alive`,
`GET /api/rounds/`, la pagina `/rondas` y `/rondas/<tipo>`, el enlace «Buscar rondas» en Partidas, los e2e y las dos filas
de `metricas.md`. Sin migracion, `recompute` ni dependencias.

**Criterio -> test** (`test_buscador_rondas.py`, 23, salvo aviso):
- Pagina, tipos y URL: un test por tipo (la ronda que queda fuera falla solo en la segunda condicion),
  `test_tipo_desconocido_son_todas`, `buscadorRondas.test.js`, `filtrosUrl.test.js`, `titulo.test.js` y, en
  `buscador-rondas.spec.js`, «elegir un tipo lista sus rondas…» (recarga incluida) y «un tipo inventado muestra todas…».
- Resultado y winrate: `test_sin_ganador_suma_al_total_y_no_al_winrate`,
  `test_resultado_ganada_y_perdida_dejan_fuera_la_sin_ganador`, `test_el_resultado_se_suma_al_tipo`; e2e «el resultado se
  suma al tipo y Limpiar borra todo».
- Endpoint paginado y su orden: `test_api`, `test_api_acota_la_pagina_y_no_se_cae_con_basura`,
  `test_orden_de_la_mas_nueva_a_la_mas_vieja`, `test_paginas_sin_repetir_ni_saltar`; e2e «las paginas avanzan…».
- Fila que lleva a su ronda: el primer e2e, hasta la pestaña de la ronda activa, con la consola limpia.
- Excluidas y consultas: `test_excluida_no_cuenta`, `round-search` en `COMPARADAS`, `test_consultas_constantes` (3).

**Desvios del diseno:**
- **Clave de paginado propia** (`claveDeBusqueda`): la de `partidas.js` descarta lado, operador y sitio, que aca si
  filtran; con ella, filtrar por lado en la pagina 3 pedia la 3 de otra lista. Lo fija el e2e de las paginas.
- **Cambiar de tipo reemplaza la entrada del historial** (`replace`), como los selects de la barra: Atras vuelve a la
  pagina de antes. Volver desde el detalle conserva tipo y filtros igual.
- **Una sola ruta con segmento opcional** (`/rondas/:tipo?`) y no dos: con dos, conservar el resultado al cambiar de tipo
  dependeria de como React Router reusa el componente.
- La cuenta (`role="status"`) queda vacia mientras carga: la de la busqueda anterior junto al tipo nuevo seria falsa.
- Nota vacia: «Ninguna ronda con estos filtros. Cambia alguno o usa Limpiar.», la misma de las otras paginas; sirve
  tambien sin tipo elegido. `api.js` no se toco: la pagina llama a `useApi`, como las demas.
- `test_la_pagina_ofrece_los_mismos_tipos` (agregado): un tipo que la API no conoce trae todas, asi que una clave mal
  escrita en la pagina no fallaria en ningun lado.
- `styles.css` (agregado): entre 600 y 1100 px los enlaces del menu llevan 8 px a los lados en vez de 12. Medido: la barra
  mide lo mismo que con diez secciones a 1280, 1024, 900 y 640 px (78, 78, 103 y 148 px).

**Comprobado aparte:** cada tipo contado en SQL directo sobre `seed_demo` da lo mismo que el agregado y que el spike del
diseno (203, 2, 8, 15, 27, 27, 160, 0 y 12). Siete mutaciones, todas en rojo: los tres tipos de dos condiciones sin la
segunda (o con `won` en vez de `my_team_won`), `kills > 3`, el orden sin desempate, el winrate sobre el total y la etiqueta
de mapa sin `_etiquetar_corte`. Capturas a 1280, 1024, 640 y 375 px: la pagina no desborda, y en 640 y 375 px la tabla es
una region con nombre y foco.

`verificar.sh`: VERDE 3d941f5ab (1578 tests backend, 554 vitest, 184 e2e).

Skills: error-handling-as-design (de turno, skillsf99: la API nunca devuelve un 0 % donde no hay dato, un tipo desconocido
no puede pasar callado entre pagina y API).
Skills del repo: test-driven-development (rojo antes del codigo: 22 tests por `find_rounds` y la ruta inexistentes, y tres
archivos de vitest), modern-web-guidance (`forms`: etiqueta visible por select; `accessibility`: sin region viva para
«cargando»), ux-copy (nota vacia y ayuda del panel con los terminos de la app), verification-before-completion (salidas
de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

### Hallazgo del foco corregido

(dev 20261223T2018Z-r6it17, sobre dev d2b5174e fusionado sin conflictos)

**Causa.** `useApi` prendia `loading` en un efecto, o sea despues del primer render con los parametros nuevos. En ese
render la pagina recibia la respuesta anterior como definitiva: con 0 rondas y sin filtros, la guarda del `EmptyState`
la leia como base vacia y desmontaba la barra.

**Arreglo.** El sugerido por la revision, en `api.js`: el hook recuerda que peticion (`path` y query) quedo atendida y
devuelve `loading` en cierto mientras no sea la que se pide. `Rondas.jsx` no cambia: su guarda `!loading` ya alcanza.

**Otro efecto de la misma causa,** visto con las respuestas demoradas a mano y un `MutationObserver` sobre la cabecera: la
cuenta anterior se pintaba un render bajo el tipo nuevo («Perdiste la apertura» con «203 rondas · ganaste el 57%»; «3 bajas
o más» con «12 rondas»), y es una region `role="status"`. Con el arreglo pasa siempre por vacia. En la misma sonda: cambiar
dos veces de tipo con la primera respuesta llegando tarde, volver al tipo anterior antes de que conteste el otro, «Limpiar»
desde 0 rondas y doble clic en «Siguientes» (101–150) terminan en lo que dice el control.

**Tests** (`buscador-rondas.spec.js`): «quitar en «Tipo de ronda» lo que dejaba 0 rondas no suelta el foco» (el de la
revision) y el mismo caso con «Periodo». Los dos caen en `toBeFocused` con el `api.js` anterior y pasan con este.

**Fuera de esta ficha:** el mismo paso (`?days=7` y «Todo el historial») tambien suelta el foco en Coach, Operadores,
Compañeros, Duelos y Tendencias. No es esta causa y el arreglo del hook no las corrige: `SinRondasFiltradas` y la
pagina con datos son arboles distintos, y la barra se vuelve a montar al pasar de uno a otro. Va con Partidas a una
idea de `ALCANCE.md`.

`verificar.sh`: VERDE aafda4c36 (1603 tests backend, 564 vitest, 188 e2e).

Skills: click-path-audit (de turno, skillsf99: cada control de la pagina seguido hasta su estado final; de ahi sale la
cuenta vieja bajo el tipo nuevo).
Skills del repo: systematic-debugging (causa antes del arreglo; separo las otras cinco paginas, que tienen otra),
test-driven-development (rojo antes del codigo), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2026-12-23 sobre d595c03c (revisor 20261223T1957Z-r6it15; la rama con `origin/dev` d4cb563f fusionado, sin conflictos).

- [bug] [MEDIUM] frontend/src/pages/Rondas.jsx, la guarda de `EmptyState`
  Que pasa: al pasar de una busqueda con 0 rondas a «Todas», la pagina monta por un render «Todavía no hay replays
  importados» en lugar de la barra: el select con foco se desmonta y el foco cae al `body`.
  Como reproducirlo: sobre `seed_demo`, en `/rondas`, foco en «Tipo de ronda», elegir «3 bajas o más» (0 rondas) y
  volver a «Todas»: `document.activeElement` es `BODY` a 1280, 1024, 600 y 375 px, y un `MutationObserver` ve el
  `.empty-state`. Quien recorre el select con flechas pierde el lugar y empieza desde «Saltar al contenido» (WCAG
  2.4.3). Lo mismo hace «Resultado». La guarda `!loading` esta para evitar justo eso y no alcanza: `useApi` prende
  `loading` en un efecto, asi que el primer render tras el cambio trae la respuesta vieja (`total: 0`) con `loading`
  en falso.
  Arreglo sugerido: que `loading` sea cierto ya en ese render. Probado aca y descartado sin commitear: en `useApi`,
  guardar en el `finally` que peticion (`path` + `serialized`) quedo atendida y devolver
  `loading: loading || atendida !== pedida`; con eso el foco se queda en el select y el `EmptyState` no aparece. Toca un
  hook comun: si se prefiere algo local, vale cualquier guarda que no mire una respuesta de otra busqueda.
  Test que falta, en `buscador-rondas.spec.js` (hoy falla en la ultima linea):

  ```js
  test('volver a Todas desde un tipo sin rondas no suelta el foco', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/rondas/tres-bajas')
    await expect(page.getByText('0 rondas.', { exact: true })).toBeVisible()
    const tipo = page.getByLabel('Tipo de ronda')
    await tipo.focus()
    await tipo.selectOption('')
    await expect(page.locator('tbody tr')).toHaveCount(50)
    expect(errores).toEqual([])
    await expect(tipo).toBeFocused()
  })
  ```

Fuera de esta ficha, ya estaba en dev: Partidas pierde el foco igual al volver de «Empate» (0 partidas) a «Todos», y ahi
la guarda ni siquiera mira `loading`; el arreglo de `useApi` solo no la corrige. Queda como idea en `ALCANCE.md`.

Lo demas, sin hallazgos. Numeros (validate-data): los ocho tipos recalculados en Python fila por fila sobre `seed_demo`
dan los mismos `total`, `decided`, `won` y las mismas rondas; coinciden, sin filtro y por lado, con el Resumen (`opening_kills` 15,
`opening_deaths` 27, `untraded_deaths` 160, `clutch_rounds` 2, winrate tras apertura 60,0 y 48,1) y con
`/api/rounds/lost-alive/` (12 de 87). Las cinco paginas juntan 203 rondas sin repetir y en orden; el nombre de cada mapa
es el del listado de Partidas. Doce consultas con parametros borde dan 200. Mutaciones: la apertura sin la condicion del
trade, el winrate sobre el total y el orden sin `match_id` caen; `died=False` por `survived=True` no cae porque hoy son
lo mismo (`metrics.py`). Volver con Atras desde el detalle conserva el tipo; sin desborde a 1280, 1024, 600 y 375 px.
Criterios: los seis tienen su test o su verificacion; `styles.css` y el test de tipos estan explicados en Implementacion.

`verificar.sh`: VERDE d595c03cd (1590 tests backend, 557 vitest, 185 e2e). No caza el hallazgo: ningun e2e mira el foco.

Veredicto: corregir antes de entregar, por el foco perdido.

Skills: validate-data (de turno, skillsf99: recuento por otra via y cruce con los paneles que ya muestran el mismo numero).
OMC: plan=— · revisión=1 hallazgo (pasadas propias en los dos ejes con `revision.md`, sin subagente) · verificación=—

### Segunda pasada, 2026-12-23 sobre 2ed2a293

(revisor 20261223T2027Z-r6it18, como QA sin `revisado` que pudiera firmar; dev d2b5174e ya incluido)

**El hallazgo del foco esta cerrado.** En Chromium sobre `seed_demo`, con el foco en «Resultado», «Tipo de ronda» y
«Periodo», elegir algo y volver a «Todas» deja el foco en el mismo select y la cuenta en 203. Mutacion propia: con el
`loading` de antes en `api.js` caen los dos e2e del foco y los otros cuatro siguen verdes. El hook es comun: las otras diez
paginas del menu terminan de cargar (ningun «cargando» colgado) y la consola queda limpia.

Dos hallazgos, los dos LOW; no frenan y van a `ALCANCE.md` como una sola idea:

- [bug] [LOW] frontend/src/buscadorRondas.js, `SIEMPRE_PERDIDAS` y `muestraWinrate`
  Que pasa: «Ganaste un 1vX» muestra un porcentaje que la busqueda ya fija: «2 rondas · ganaste el 100% (2 de 2), pocas
  rondas.» en `/rondas/clutch-ganado`.
  Por que es cierto: `one_vx` solo se da al equipo ganador (`metrics.one_vx`; sin ganador conocido la ronda no entra en
  `decided`), asi que siempre es 100%. El propio modulo y `metricas.md` dicen que un porcentaje fijado no sale.
  Arreglo sugerido: sumar `clutch-ganado` a los tipos con resultado fijo (y renombrar la lista), un caso en
  `buscadorRondas.test.js` y nombrarlo en la fila **Buscador de rondas**.
- [bug] [LOW] frontend/src/pages/Rondas.jsx, botones «Siguientes» y «Anteriores»
  Que pasa: con el teclado, llegar a la ultima pagina deshabilita «Siguientes» con el foco puesto y el foco cae al `body`.
  Como reproducirlo: `/rondas`, foco en «Siguientes», Enter hasta «201–203 de 203»: `document.activeElement` es `BODY`.
  Es el patron que ya usa Partidas (`Matches.jsx`), por eso no frena esta ficha.
  Arreglo sugerido: `aria-disabled` y sin accion, como «Importar replays» (ficha 153), en las dos paginas.

Lo demas, sin hallazgos: ocho tipos con la cuenta del diseno; «Limpiar» borra tipo y resultado; paginar y cambiar de
filtro vuelve a la primera; ningun control manda `{}` salvo «Limpiar», asi que vaciar un select no borra el tipo.

`verificar.sh`: VERDE 2ed2a2935 (1603 tests backend, 564 vitest, 188 e2e).

Veredicto: aprobar.

Skills: click-path-audit (de turno, skillsf99: cada control de la pagina hasta su estado final; de ahi sale el foco de
«Siguientes»).
Skills del repo: verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=2 hallazgos (0 arreglados; pasadas propias en los dos ejes con `revision.md`, sin subagente) · verificación=—

## QA 2026-12-23 sobre a9aabe37

(qa 20261223T2127Z-r6it22; c0a4d7e9 de dev ya incluido) `verificar.sh`: VERDE a9aabe37c (1619 tests backend, 574 vitest,
189 e2e). `runserver` sobre tres bases temporales: vacia, `seed_demo` y una armada con `tests/factories.py` (146 rondas
tuyas, 34 sin ganador, partidas con la misma hora, una de un solo jugador, un nick igual al tuyo, una ronda sin bajas, lado,
sitio ni operador, y una partida excluida llena de rondas que cumplirian casi todos los tipos).

1. *Pagina y tipos*: `curl '/api/rounds/?kind=K&result=R'` contra SQL directo, los 9 tipos por los 3 resultados en las tres
   bases: 81 de 81 iguales en `total`, `decided`, `won` y `winrate`. En Chromium, `/rondas/xx` muestra todas, el tipo queda
   en la URL al recargar y el enlace de Partidas y el menu llevan. **Cumple.**
2. *Resultado y winrate*: a mano, 39 ganadas de 112 con ganador = 34,8 % y 34 sin ganador de 146 (sembrada); 116 de 203 =
   57,1 % (`seed_demo`). La pagina dice «146 rondas · ganaste el 35% (39 de 112) · 34 sin ganador.». **Cumple.**
3. *Endpoint*: las paginas de 50 juntan las mismas rondas y en el mismo orden que el SQL. Veinte consultas borde (`until=foo`,
   `limit=-1`, `offset` de 20 digitos, `kind=%00`, `session=foo`, `page=-1`...) dan 200; un POST, 403; sin trazas. **Cumple.**
4. *Fila a su ronda*: e2e «elegir un tipo...», y con teclado Enter sobre la fecha abre `/partidas/29#ronda-5`; Atras
   conserva tipo y filtros. Consola limpia. **Cumple.**
5. *Excluida y consultas*: la excluida no aparece en ninguna busqueda; `test_consultas_constantes` (3). **Cumple.**
6. *Definiciones*: la fila **Buscador de rondas** nombra la metrica de cada tipo y los SQL de (1) salen de ella. **Cumple.**

Mutaciones, todas en rojo: `apertura-perdida` con la condicion del trade (1 test), el winrate fijo en 0 (3), la excluida sin
filtrar (2) y una consulta por fila (1).

Accesibilidad en `/rondas`: 0 Critical, 0 Major. Tab recorre menu, nueve selects con etiqueta, CSV y fechas, siempre con foco
visible; las flechas en «Tipo de ronda» no sueltan el foco; contraste minimo 5,71:1; sin objetivos de menos de 24 px ni
desborde a 1280, 1024, 640, 375 y 320 px. Un Minor que ya estaba en todas las tablas: el enlace de la fecha no se ve como
enlace. Con `design-critique` sale ademas que «Descargar CSV» baja solo la pagina a la vista. Los dos van a `ALCANCE.md`.
Bundle inicial: 204605 -> 205053 bytes (+0,2 %).

Skills: tech-debt (de turno, skillsf99: la paginacion esta copiada en `Matches.jsx` y `Rondas.jsx`, impacto 2, riesgo 2,
esfuerzo 1; se anota en la idea T28, que arregla las dos copias).
Skills del repo: accessibility-review (0 Critical, 0 Major, 1 Minor previo), design-critique (1 idea), validate-data
(116/203 y 39/112 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (pasada propia, 6 de 6 VERIFIED, sin subagente)

## Para el humano

(nada)
