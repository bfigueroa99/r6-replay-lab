# 159. Buscar rondas de un tipo entre todas tus partidas

estado: entregado
candado: -
rama: claude/equipo-dev/159-buscador-de-rondas
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 2
fuente: ALCANCE.md F1 (primer tramo); `replica/features.csv`, «Playlists de rondas para revisar» ([r6-replay.com](https://r6-replay.com/roadmap))
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/replays/urls.py, backend/tests/test_buscador_rondas.py, backend/tests/test_excluir_partida.py, frontend/src/App.jsx, frontend/src/api.js, frontend/src/styles.css, frontend/src/buscadorRondas.js, frontend/src/buscadorRondas.test.js, frontend/src/filtrosUrl.js, frontend/src/filtrosUrl.test.js, frontend/src/titulo.js, frontend/src/titulo.test.js, frontend/src/pages/Rondas.jsx, frontend/src/pages/Matches.jsx, frontend/e2e/buscador-rondas.spec.js, frontend/e2e/humo.spec.js, frontend/e2e/navegacion-movil.spec.js, docs/metricas.md
turnos: po 20261223T1732Z-r6it06, arquitecto 20261223T1800Z-r6it09, dev 20261223T1906Z-r6it12, revisor 20261223T1957Z-r6it15, dev 20261223T2018Z-r6it17, revisor 20261223T2027Z-r6it18, qa 20261223T2127Z-r6it22, release 20261223T2127Z-r6it22

## PR

Titulo: `[equipo-dev][fullstack] Rondas: todas tus rondas de un tipo, y cada una a un clic`

### Que cambia

Una página nueva, **Rondas**, junta todas tus rondas de un tipo entre todas las partidas: clutches ganados o perdidos,
aperturas ganadas, perdidas o perdidas sin trade, muertes sin trade, 3 bajas o más y rondas perdidas estando vivo. Usa los
filtros de siempre, suma uno por resultado, dice cuántas son y tu winrate en ellas, y la fecha de cada fila abre la partida en
esa ronda. Está en el menú y enlazada desde Partidas; el tipo elegido queda en la URL.

### Por que esto y no otra cosa

Ficha 159, primer tramo de la idea F1 (buscador de rondas). La app decía cuántas rondas de cada tipo tenías, pero casi nunca
cuáles. Descartado: el tipo como `?tipo=`, porque la barra global reescribe la query y lo borraría; y recorrerlas una tras
otra desde el detalle, que es el tramo siguiente (F32).

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega, corrido antes del merge; en la QA, sobre a9aabe37c, 1619
  tests backend, 574 vitest y 189 e2e.
- Tests nuevos: `test_buscador_rondas.py` (23: una ronda que entra y otra que no por cada tipo, ronda sin ganador, orden,
  páginas, filtros, excluida, 3 consultas fijas), `buscadorRondas.test.js` y `buscador-rondas.spec.js`; la ruta entra a
  `test_excluir_partida.py`.
- QA: los 9 tipos por 3 resultados contra SQL directo en tres bases, 81 de 81 iguales; 20 consultas con parámetros borde, sin
  errores; teclado, contraste (mínimo 5,71:1) y ancho a 1280, 1024, 640, 375 y 320 px; cuatro mutaciones en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=1 y 2 hallazgos [revisor, dos pasadas; el del foco, arreglado] ·
  verificación=PASS [qa]. Todas en pasada propia, sin subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  systematic-debugging, accessibility-review, design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración, `recompute` ni dependencias. Toca `useApi`, el hook común a todas las páginas: `loading` ahora es cierto desde
el primer render con parámetros nuevos; el e2e recorre todas. No entra combinar dos tipos (F33) ni recorrer la lista desde el
detalle (F32). Dos detalles menores conocidos, en la idea T28: «Ganaste un 1vX» muestra un 100 % que la búsqueda ya fija, y
llegar a la última página con el teclado suelta el foco (en Partidas también).

### Como probarlo en 2 minutos

1. `cd frontend; npm run build` y `cd backend; python manage.py runserver`.
2. Abrir `http://127.0.0.1:8000/rondas`: arriba, cuántas rondas tienes y tu winrate.
3. En «Tipo de ronda», «Perdiste la apertura»: la URL pasa a `/rondas/apertura-perdida` y cambia la cuenta.
4. Clic en la fecha de una fila: se abre la partida en esa ronda. Atrás vuelve al mismo tipo.

### Para el humano

Nada.

### Candidatos descubiertos

Ideas en `ALCANCE.md`: que «Descargar CSV» baje todas las rondas encontradas y no solo la página a la vista, y que los enlaces
de las tablas se vean como enlaces.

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

## Diseno e implementacion

(arquitecto r6it09, dev r6it12 y r6it17; el detalle completo queda en `git log`)

- `find_rounds` y `TIPOS_DE_RONDA` en `aggregates.py`, sobre `base_queryset` (ya deja fuera las excluidas); tres consultas
  fijas. El orden desempata por `match_id` y `number`. La etiqueta del mapa sale de `_etiquetar_corte`, que no depende de las
  filas de la pagina.
- El tipo va como segmento (`/rondas/:tipo?`) y no en la query. Una clave que la API no conoce trae todas, asi que
  `test_la_pagina_ofrece_los_mismos_tipos` compara las dos listas.
- `claveDeBusqueda` es propia: la de Partidas ignora lado, operador y sitio, que aca filtran.
- El winrate no sale cuando la busqueda ya lo fija; con menos de 30 rondas con ganador dice «pocas rondas».
- `useApi` recuerda que peticion quedo atendida: antes, el primer render con parametros nuevos mostraba la respuesta vieja como
  definitiva. `styles.css`: entre 600 y 1100 px los enlaces del menu llevan 8 px a los lados, por las once secciones.

## Revision

(revisor r6it15 sobre d595c03c y r6it18 sobre 2ed2a293) Veredicto: aprobar. Un MEDIUM corregido: volver a «Todas» desde un
tipo con 0 rondas desmontaba la barra y soltaba el foco (WCAG 2.4.3); lo fijan dos e2e. Dos LOW que no frenan, en la idea T28.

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
