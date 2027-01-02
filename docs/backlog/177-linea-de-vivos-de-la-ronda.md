# 177. Cuantos quedaban vivos en cada momento de la ronda

estado: aprobado
candado: release 2027-01-02 04:25
rama: claude/equipo-dev/177-linea-de-vivos-de-la-ronda
tipo: funcionalidad
epica: revision-de-rondas
area: frontend
prioridad: 3
fuente: ALCANCE.md F13; `replica/features.csv`, «Como cambia la ventaja numerica dentro de la ronda» (should, partial)
archivos: frontend/src/lineaDeVivos.js, frontend/src/lineaDeVivos.test.js, frontend/src/casosLineaDeVivos.json, frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css, frontend/e2e/linea-de-vivos.spec.js, backend/tests/test_casos_linea_de_vivos.py, docs/metricas.md
turnos: po 20261224T0123Z-r6it38, arquitecto 20261224T0128Z-r6it39, dev 20261224T0259Z-r6it49, revisor 20270102T0404Z-r6it55, qa 20270102T0415Z-r6it59

## PR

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

(arquitecto 20261224T0128Z-r6it39, sobre dev b17f188d) Implementar despues de #161, #167 y #174: las dos primeras comparten `metricas.md` y la 174, `styles.css`. Filtros
duros: pasa. Solo frontend: `/api/matches/<id>/` ya trae todo. No es un grafico (sin escala ni ejes): es una lista de estados en texto, con el color de refuerzo.

**La regla es la de `ventaja_maxima`** (`metrics.py`), que decide el +N de la pestaña. Por eso se ajusta un criterio: **un paso por momento y no por salida**. Las salidas seguidas con el
mismo reloj van juntas (un trade en el mismo segundo pasa de 5v5 a 4v4). Con un paso por baja, la tira mostraria un 5v4 que la pestaña niega. Spike: el mayor +N de
la tira contra `ventaja_maxima` en 20.203 rondas (203 de `seed_demo` y 20.000 al azar con relojes repetidos, en 0, abandonos y nicks ajenos), 0 diferencias.

**`frontend/src/lineaDeVivos.js`**, `lineaDeVivos(ronda, miEquipo) -> [{ mios, suyos, segundo }]`:
1. `miEquipo` que no es un numero >= 0, o un equipo sin jugadores en `players`: `[]`. El primer paso es el arranque, con `segundo: null`.
2. Eventos por `order` (no por reloj: en `seed_demo` no va ordenado, idea T7). Salen `Kill` (el `target`), `Death` y `PlayerLeave` (el `actor`). Un nick ajeno a la ronda o que ya salio
   se ignora.
3. `relojFinal` = el `clock` de la ultima salida del feed con reloj (se busca antes de filtrar nicks, como en Python). Una salida con `clock` 0 o igual a `relojFinal` siempre
   abre paso: tras un plant el reloj queda quieto y ya no dice que fueran simultaneas. Las demas se suman al paso anterior si tienen su mismo `clock`.
4. `segundo` = `Math.round(elapsed)`. `null` sin reloj, y tambien desde la segunda salida con `relojFinal`: el reloj ya no avanzaba y repetirlo seria inventar. `0` para un `PlayerLeave`
   en la preparacion (algun evento posterior tiene un `clock` mayor, la regla de `_salidas` en `narrative.py`): `elapsed` ahi da un segundo falso.
5. Con un solo paso (nadie salio), `[]`.
Y `estadoDe({ mios, suyos }) -> 'ventaja' | 'parejo' | 'desventaja'`.

**`MatchDetail.jsx`**, `<LineaDeVivos round={round} />` entre el `summary` y `<Timeline>`; llama a `lineaDeVivos(round, myTeam(round))` y con `[]` devuelve `null`:
- una nota visible «Vivos, tu equipo primero» con `id`, y `<ol className="linea-vivos" aria-labelledby=...>`;
- cada `<li className={estadoDe(paso)}>`: `<b>4v5</b>` y, si hay `segundo`, ` <span>32 s</span>`. Con `segundo` nulo no se pone nada (ni «0 s» ni guion).

**`styles.css`**, junto a `.timeline`: `.linea-vivos` flex con `flex-wrap: wrap`, `gap: 6px`, sin viñetas ni padding. El texto queda en `--text` y el segundo en `--muted`; el estado es un borde
inferior de 3 px (`--good`, `--bad`, `--muted`), como el `.dot` de las pestañas. Envuelve en vez de desplazarse: a 375 px se lee entera.

**Tests (skill de turno testing-with-discernment: la regla una sola vez, contra la de Python; nada de probar el CSS en vitest).**
- `frontend/src/casosLineaDeVivos.json`, casos con `nombre`, `jugadores`, `eventos`, `equipo`, `pasos` y `max_advantage`, leidos de los dos lados como `casosApertura.json`: bajas sueltas;
  trade en el mismo segundo; teamkill; `Death` sin autor; quien se fue y despues figura muerto; abandono en la preparacion; salida sin reloj; tres salidas con el reloj final; nick ajeno;
  ronda sin bajas; eliminacion entera (el Xv0 se muestra y no cuenta como ventaja).
- `lineaDeVivos.test.js`: `pasos` de cada caso; sin equipo, `[]`; `players` o `events` ausentes no rompen; `estadoDe`.
- `backend/tests/test_casos_linea_de_vivos.py`: `ventaja_maxima` de cada caso es el `max_advantage` del JSON; y el del JSON es el mayor `mios - suyos` de `pasos` sin contar el arranque y
  hasta el primer equipo en cero. Si una de las dos reglas cambia, cae uno.
- `frontend/e2e/linea-de-vivos.spec.js`, consola limpia: en una partida de `seed_demo`, el primer paso cuenta los jugadores que da la API; en una ronda con marca de ventaja tirada, el mayor
  +N de la tira es el de la pestaña; a 375 px la pagina no se desplaza de costado y el ultimo paso queda dentro del ancho; con la ruta interceptada y una ronda sin eventos, no hay tira.

**`docs/metricas.md`**, fila **Línea de vivos** junto a *Fases de la ronda*: jugadores de cada equipo que siguen en la ronda tras cada momento con salidas; misma regla que *Ventaja numérica tirada*
(mismo segundo junto; abandono y teamkill restan); cuando no se pone el segundo; y el limite: desde Y9S1 el `.rec` no trae los abandonos, asi que quien se fue figura vivo.

**Orden:** JSON y los dos tests en rojo -> `lineaDeVivos.js` -> componente y estilo -> e2e -> `metricas.md`.

**Puede romperse:** los e2e del detalle que buscan «s» o «v» sueltos sin acotar, o `ol`/`li` fuera de `.timeline`. `summary` no choca: habla de segundos en inferioridad, no de pasos.

**Verificacion manual:** una ronda propia con un trade rapido y una con plant: contar vivos en el feed y comparar.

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

### Revision 2027-01-02 sobre 5a01c2d1 (revisor 20270102T0404Z-r6it55)

Veredicto: **aprobar**. Primero el diff a ciegas, con `revision.md`; despues esta ficha. Rama fusionada con dev b18b801f (trae la 176), sin conflictos.

- [bug] [LOW] `frontend/src/lineaDeVivos.js:41`
  Que pasa: un abandono en la preparacion cuyo reloj coincide con el ultimo de la ronda gasta el `finalVisto`, y la primera baja con ese reloj sale sin su segundo.
  Como reproducirlo: 2v2, `PlayerLeave B1` a 30 (preparacion), `Kill` de A1 a 100, `Kill` de B2 a 30: el ultimo paso queda «1v0» sin «150s». Falta un dato, no se inventa ninguno, y los vivos y el
  +N salen bien. Pide un abandono en la preparacion (solo los traen los `.rec` anteriores a Y9S1) y la coincidencia del segundo.
  Arreglo sugerido: que la salida a la que `segundoDe` le da 0 por irse en la preparacion no marque `finalVisto`, con ese caso en `casosLineaDeVivos.json`. No frena la entrega.

Lo que se comprobo:

- **Regla:** contra `ventaja_maxima`, 20.000 rondas al azar con una semilla propia (relojes repetidos, en 0 y cruzados, abandonos, nicks ajenos, los dos equipos) y las 203 rondas de `seed_demo`
  por la API: 0 diferencias en el mayor +N. Una ronda sin salidas da `[]` y la API da `max_advantage` nulo.
- **Nick contra jugador:** el servidor recorre por `player_id` y la tira por nick; los dos salen del mismo `.rec` (`ingest.py`, `players_by_name`), asi que no se separan con un cambio de nick.
- **Tests:** siete mutaciones del modulo (reloj final, repetir el segundo final, preparacion, juntar, orden, `Death`, equipo vacio): cada una tira al menos un caso.
- **Criterios:** 1, 3 y 5, los casos compartidos y el e2e del +N; 2, el texto «4v5» y su segundo, con contraste sobre el fondo de 5,2 (segundo) y 4,5 o mas (bordes); 4, `ronda sin bajas ni
  abandonos: sin tira` y el e2e sin eventos, y sin tu fila usa `myTeam`, como el feed; 6, el e2e a 375 px. Ademas, a mano en la app real a 1280, 375 y 320 px: sin desplazamiento de costado, la tira
  cambia con cada pestaña y la consola queda limpia.
- **Reglas:** el diff no sale de `archivos:`; la fila de `metricas.md` esta y dice lo que hace el codigo; sin dependencias, red, `print` ni `console.log`.
- **Cruce con la cola:** `git merge-tree` con la 173 y la 181, sin conflictos.
- **Puerta:** verificar.sh VERDE 5a01c2d1 (1785 tests backend, 673 vitest, 225 e2e).

Para QA: en `seed_demo` los segundos de la tira pueden bajar de un paso al siguiente (idea T7: los relojes del seed no van en orden). No es un bug de la tira.

Skills: no aplica. Skill de turno: code-simplification (el modulo y el componente: nada que simplificar sin cambiar la regla). Skills del repo: verification-before-completion.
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
  nick (`players_by_name`), asi que esa ronda ya sale mal hoy. Va con el LOW de la revision a `ALCANCE.md` (T51).

Sin migracion, `recompute`, parser, Electron ni `.ps1`: no hay Verificar en el PC.

Skill de turno: error-handling-as-design (el dato que falta queda a la vista como ausente: sin reloj no hay «0s», sin equipo no hay tira).
Skills del repo: accessibility-review (0 Critical, 0 Major), design-critique (nada nuevo de la tira), validate-data (2 valores recalculados, iguales), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con los criterios y la salida de cada comando, sin subagente)

## Para el humano

(nada)
