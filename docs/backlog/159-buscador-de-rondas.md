# 159. Buscar rondas de un tipo entre todas tus partidas

estado: en curso 2026-12-23
candado: dev 2026-12-23T19:35Z
rama: claude/equipo-dev/159-buscador-de-rondas
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 2
fuente: ALCANCE.md F1 (primer tramo); `replica/features.csv`, «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_buscador_rondas.py, backend/tests/test_excluir_partida.py, frontend/src/App.jsx, frontend/src/api.js, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/filtrosUrl.js, frontend/src/filtrosUrl.test.js, frontend/src/titulo.js, frontend/src/titulo.test.js, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/e2e/buscador-rondas.spec.js, frontend/e2e/humo.spec.js, frontend/e2e/navegacion-movil.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T1800Z-r6it09, dev 20261223T1906Z-r6it12

## PR

## Que gana quien usa la app

Una pagina que junta, con los filtros de siempre, todas tus rondas de un tipo (clutches perdidos, aperturas perdidas
sin trade, 3 bajas o mas) y abre cada una en el detalle de su partida: elegir que revisar sin entrar partida por
partida. Hoy la app dice cuantas son, pero casi nunca cuales. Es el primer tramo; el siguiente es recorrerlas una tras
otra desde el detalle (F32).

## Criterios de aceptacion

- [ ] Pagina nueva `/rondas`, en el menu y enlazada desde Partidas, con la barra de filtros global completa y un
      selector «Tipo de ronda»: todas; ganaste un 1vX (`one_vx > 0`); perdiste un 1vX (`clutch_vs > 0` y ronda perdida);
      ganaste la apertura (`opening_kill`); perdiste la apertura (`opening_death`); perdiste la apertura sin trade
      (ademas `was_traded` falso); moriste sin trade (`untraded_death`); 3 bajas o mas (`kills >= 3`); y perdiste vivo
      (`survived` y `my_team_won` falso). El tipo elegido va en la URL y un valor desconocido se lee como «todas».
- [ ] Un selector de resultado de la ronda (todas, ganadas, perdidas). Arriba de la lista, cuantas rondas son y tu
      winrate en ellas, sobre las que tienen ganador. Test con una ronda sin ganador: suma al total y no al winrate.
- [ ] Endpoint GET nuevo, paginado (50 por pagina, mismo contrato `total`/`limit`/`offset` que `/api/matches/`), de la
      ronda mas nueva a la mas vieja: fecha, mapa con su version, numero de ronda, lado, sitio, operador, bajas, si
      moriste y resultado. Test por cada tipo, con una ronda que entra y otra que no.
- [ ] Cada fila lleva a `/partidas/<id>` parada en esa ronda (el ancla que ya usan las listas de Tendencias). e2e con
      `seed_demo`: elegir un tipo, ver la cantidad de la API, abrir la primera y llegar a esa ronda; consola limpia.
- [ ] Una partida excluida no aparece ni cuenta (la ruta entra a `COMPARADAS` de `test_excluir_partida.py`), y la
      cantidad de consultas no depende de cuantas rondas haya (`assertNumQueries`).
- [ ] Los tipos usan las definiciones que ya estan en `docs/metricas.md`; se agrega la fila del buscador, que dice de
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

## Revision

## QA

## Para el humano

(nada)
