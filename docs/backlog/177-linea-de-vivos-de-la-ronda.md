# 177. Cuantos quedaban vivos en cada momento de la ronda

estado: entregado
candado: -
rama: claude/equipo-dev/177-linea-de-vivos-de-la-ronda
tipo: funcionalidad
epica: revision-de-rondas
area: frontend
prioridad: 3
fuente: ALCANCE.md F13; `replica/features.csv`, «Como cambia la ventaja numerica dentro de la ronda» (should, partial)
archivos: frontend/src/lineaDeVivos.js, frontend/src/lineaDeVivos.test.js, frontend/src/casosLineaDeVivos.json, frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css, frontend/e2e/linea-de-vivos.spec.js, backend/tests/test_casos_linea_de_vivos.py, docs/metricas.md
turnos: po 20261224T0123Z-r6it38, arquitecto 20261224T0128Z-r6it39, dev 20261224T0259Z-r6it49, revisor 20270102T0404Z-r6it55, qa 20270102T0415Z-r6it59, release 20270102T0415Z-r6it59

## PR

`[equipo-dev][frontend] Cada ronda muestra cuántos quedaban vivos en cada momento`. Sin migracion, `recompute` ni dependencias. Como probarlo, en el PR.
La corrida de `check.sh` del commit de entrega, en el PR.

## Que gana quien usa la app

En el detalle de la ronda, una tira arriba del feed muestra la ronda de un vistazo: 5v5, 4v5, 4v4, 3v4, cada una con el segundo en que empezo. Se ve
cuando se dio vuelta sin leer el feed baja por baja ni contar vivos de memoria.

## Criterios de aceptacion

- [x] La tira empieza con los jugadores de cada equipo en esa ronda (tu equipo primero) y suma un paso por cada momento con salidas (baja, muerte sin autor,
      teamkill o abandono); las del mismo segundo van en un solo paso, como en la marca de ventaja tirada. Un jugador sale una sola vez. Casos en vitest.
- [x] Cada paso dice los vivos en texto («4v5») y el segundo jugado. El color (ventaja, parejo, desventaja) solo acompaña al texto.
- [x] Una salida sin reloj, o de alguien que no figura en la ronda, no rompe la tira ni inventa un segundo. Casos en vitest.
- [x] En una ronda sin bajas ni abandonos no hay tira. Una sin tu fila usa el equipo marcado como tuyo, como el feed.
- [x] En las rondas con ventaja tirada, el mayor +N de la tira coincide con la marca de la pestaña (ficha 140), o el diseño dice en que casos no y la
      pagina no se contradice.
- [x] A 375 px la pagina no se desplaza de costado y la tira se lee entera. e2e con la app real y consola limpia.

## Fuera de alcance

- Tocar un paso para ir a su baja en el feed (idea F36).
- Sumar la tira al texto de «Copiar ronda».
- La chance de ganar desde cada estado (idea K1) y rondas dadas vuelta en inferioridad (idea F12).

## Notas del PO

- Sin backend: `/api/matches/<id>/` ya trae por ronda `events` (con `kind`, `actor`, `target`, `clock`, `elapsed`, `order`) y `players` con `team_index`.
- Ya existen dos recorridos de vivos en el servidor con reglas finas: `ventaja_maxima` (`metrics.py`: junta las salidas del mismo segundo) y
  `_salidas` (`narrative.py`: quien se fue en la preparacion nunca jugo la accion). La tira tiene que decir lo mismo que esas dos frases en la misma pagina.
- En `seed_demo` tu muerte va con `order=0` antes de tus bajas aunque su reloj sea posterior (idea T7): el e2e no puede asumir relojes ordenados.
- La 174 (en cola) cambia el ancho del detalle de ronda en `styles.css`: disenar mirando su rama.

## Diseno

(arquitecto 20261224T0128Z-r6it39, sobre dev b17f188d) Filtros duros: pasa. Solo frontend: `/api/matches/<id>/` ya trae todo. No es un grafico: es una lista de estados en texto, con el color de
refuerzo. La regla es la de `ventaja_maxima` (`metrics.py`), que decide el +N de la pestaña: **un paso por momento y no por salida**, porque con uno por baja la tira mostraria un 5v4 que la pestaña
niega (un trade en el mismo segundo pasa de 5v5 a 4v4). `lineaDeVivos(ronda, miEquipo)` recorre el feed por `order`; las salidas con el reloj final o sin reloj van de a una; `segundo` es `null` sin
reloj y desde la segunda con el reloj final, y 0 para quien se fue en la preparacion. Los casos viven una vez, en `casosLineaDeVivos.json`, y los leen vitest y Python. La tira envuelve en vez de
desplazarse. El detalle completo, en `git log`.

Skills: no aplica. Skills del repo: ninguna (dataviz no: no hay grafico). Skill de turno: testing-with-discernment.
OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

(dev 20261224T0259Z-r6it49, el 2026-12-28 sobre dev 8a9654eb: el turno se corto el 24 y siguio aca) Como el diseno: `lineaDeVivos.js`, `<LineaDeVivos>` arriba del feed, su estilo, los casos
compartidos y la fila «Línea de vivos» de `metricas.md`. Solo frontend; sin migracion, `recompute` ni dependencias.

- **En rojo antes:** el vitest, sin modulo. `test_casos_linea_de_vivos.py` paso de entrada, como tenia que ser: fija que los casos dicen lo mismo que `ventaja_maxima`, que no cambia.
- **Criterios:** pasos, mismo segundo, salidas unicas, sin reloj y nicks ajenos, los 13 casos de `casosLineaDeVivos.json`; texto y segundo, y el +N igual al de la pestaña, `la tira arranca con los
  jugadores de la ronda y llega al mismo +N que la pestaña`; sin eventos no hay tira, `una ronda sin eventos no tiene tira`; el telefono, `a 375 px una ronda con diez salidas se lee entera…`.
- **Contra Python al azar:** 20.000 rondas (1 a 5 por equipo, relojes repetidos y en 0, abandonos, nicks ajenos, los dos equipos como tuyo): 0 diferencias entre el mayor +N de la tira y
  `ventaja_maxima`.
- **Mutaciones:** sin el reloj final, sin la regla de la preparacion, sin ordenar por `order`, sin juntar el mismo reloj y repitiendo el segundo final: cada una tira al menos un caso.
- **Desvios:** el segundo va pegado («32s» y no «32 s»), como «duró 160s» y «Murio a los» en la misma pagina. El e2e del telefono intercepta una ronda 5v5 con nueve salidas: las del seed tienen
  menos de cinco bajas y no probaban el caso largo.
- **Conflicto posible:** la 173 suma un import y un panel en `MatchDetail.jsx`, en otras lineas.

Skills: no aplica. Skill de turno: make-interfaces-feel-better (skillsf99): cifras tabulares, borde solo para el estado y sin animacion.
Skills del repo: test-driven-development (rojo arriba), modern-web-guidance (`accessibility`: lista nativa con nombre, el color nunca solo), verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia con `revision.md`, sin subagente) · verificación=—

## Revision

2027-01-02 sobre 5a01c2d1 (revisor 20270102T0404Z-r6it55). Aprobar. 20.000 rondas al azar y las 203 de `seed_demo` contra `ventaja_maxima`, 0 diferencias; siete de siete mutaciones caen; a mano a
1280, 375 y 320 px. Un LOW que no frena (`lineaDeVivos.js:41`): un abandono en la preparacion cuyo reloj coincide con el ultimo de la ronda deja sin segundo a la primera baja con ese reloj. Falta un
dato, no se inventa ninguno. `verificar.sh`: VERDE 5a01c2d1 (1785 tests backend, 673 vitest, 225 e2e).

Skills: no aplica. Skill de turno: code-simplification. Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo (0 arreglados; pasada propia en los dos ejes, sin subagente) · verificación=—

## QA 2027-01-02 sobre 95953a48 (qa 20270102T0415Z-r6it59)

Con dev b18b801f adentro. Ejercitada la app, no el diff. Los seis criterios pasan: `aprobado`.

- `check.sh` (con `verificar.sh`): VERDE 95953a484, 1785 tests backend, 673 vitest, 225 e2e.
- **Base armada con `factories.py`** (scratchpad), `runserver` y Chromium, ronda por ronda: 3v3 con vuelta, «3v3, 2v3 10s, 2v1 30s, 1v1 90s» y `+1` en la pestaña; sin eventos, sin tira; sin tu fila,
  «3v3, 3v2 60s, 2v2 62s» con el equipo marcado como tuyo; abandono en la preparacion, «2v2 0s»; sin reloj, pasos sin segundo; seis salidas con el reloj final, seis pasos y solo el primero con
  segundo; siendo tu el equipo 1, los tuyos primero; un nick ajeno no saca a nadie; partida de un jugador y partida sin rondas, sin tira y sin romperse.
- **Seed por la API:** 203 rondas, 0 diferencias entre el mayor +N de la tira y `max_advantage`, y 0 entre el ultimo paso y los que no figuran como salidos en el feed.
- **Recalculado a mano** desde las filas de la base: partida 6 R1, 3v3, 2v3 (145), 2v2 (133), 2v1 (125), +1; partida 10 R3, lo mismo. Igual que la tira y que la API.
- **Bordes de la API:** `until=foo`, `page=-1`, `offset=-1&limit=foo` y `map=` dan 200; partidas 99999 y -1, 404. Base vacia: estado vacio y «Esa partida no existe». Sin trazas en el servidor.
- **Ancho:** a 1280, 640, 375 y 320 px la pagina no se desplaza y ningun paso queda afuera (nueve pasos: 2, 1, 2 y 3 filas). Consola limpia en las rondas.
- **accessibility-review:** lista con nombre «Vivos, tu equipo primero» y un elemento por paso; no suma paradas de teclado y Enter en otra pestaña la cambia. Contraste medido: texto 12,9, segundo
  5,2, bordes 4,5 o mas. Sin Critical ni Major.
- **validate-data** sobre la fila de `metricas.md`: son conteos, sin tasas ni promedios; dice cuando falta el segundo y el limite de los abandonos desde Y9S1.
- **Chunk inicial:** 206,7 -> 206,8 kB; el de `MatchDetail`, 24,0 -> 25,5 kB (+6 %).
- **Mutaciones propias:** dar paso a una salida repetida o ajena (caen 3 vitest), cambiar los colores de ventaja y desventaja (cae 1) y sacar la regla del reloj final de `ventaja_maxima` (caen 2 casos
  en Python).
- **[LOW], no frena:** con dos jugadores del mismo nick en una ronda la tira cuenta uno solo («1v2» en un 2v2) y puede no coincidir con la pestaña, que cuenta por id. El import ya une los eventos por
  nick (`players_by_name`), asi que esa ronda ya sale mal hoy. Va con el LOW de la revision a `ALCANCE.md`.

Sin migracion, `recompute`, parser, Electron ni `.ps1`: no hay Verificar en el PC.

Skill de turno: error-handling-as-design (el dato que falta queda a la vista como ausente: sin reloj no hay «0s», sin equipo no hay tira).
Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (nada nuevo de la tira), validate-data (2 valores recalculados, iguales), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con los criterios y la salida de cada comando, sin subagente)

## Para el humano

(nada)
