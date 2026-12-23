# 147. Headshots que recibes por operador rival

estado: entregado
candado: -
rama: claude/equipo-dev/147-headshots-que-recibes-por-operador-rival
tipo: funcionalidad
epica: rivales
area: fullstack
prioridad: 3
fuente: ALCANCE.md D20 (Fuera de alcance de la ficha 137: "Partirlo por operador rival (otro tramo)")
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_headshot_por_operador.py, frontend/src/muertesHeadshot.js, frontend/src/muertesHeadshot.test.js, frontend/src/pages/Duelos.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0316Z-cwWsU9i, arquitecto 20261118T1211Z-cMNRUxv, arquitecto 20261221T2112Z-crmpqE6 (revalida), dev 20261223T1646Z-r6it01, revisor 20261223T1652Z-r6it02, qa 20261223T1717Z-r6it05, release 20261223T1717Z-r6it05

## PR

Titulo: `[equipo-dev][backend] Headshots que recibes por operador rival`

### Que cambia

En Duelos, el panel «Muertes por headshot» suma una tabla «Por operador rival»: de tus muertes a manos de cada
operador, qué % fueron headshot y a cuántos puntos está de tu % general. Dice contra qué operadores te asomas
expuesto; hasta ahora solo estaba el número general, por lado.

### Por que esto y no otra cosa

Ficha 147 (épica rivales, idea D20 de `ALCANCE.md`), segundo tramo de la 137. Se cuenta del feed al consultar, sin
columna nueva. La diferencia es contra tu total y no contra el promedio de los operadores, que pesaría igual uno de
3 muertes que uno de 40.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega.
- Tests nuevos: `tests.test_headshot_por_operador` (17: conteo, base, diferencia, teamkill y baja sin autor, operador
  vacío, operador de esa ronda, corte en el borde, orden, lado, sin datos, consultas constantes, API),
  `muertesHeadshot.test.js` (3 nuevos) y el e2e «Duelos muestra los headshots que recibes por operador rival».
- QA: recuento propio del feed igual a la API en 9 de 9 casos; bordes de la API; Chromium a 1280, 640 y 375 px;
  contraste mínimo 4,61:1; mutación.
- OMC: revisión=0 hallazgos [dev] · revisión=1 LOW (0 arreglados) [revisor] · verificación=PASS [qa]. Todas en
  pasada propia, sin subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, accessibility-review,
  design-critique, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Quedan un LOW (Duelos tiene dos encabezados «Por operador rival») y una idea (el color
de la diferencia no distingue 1 punto de 20). Partirlo por mapa o por tu operador queda fuera.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/duelos`: en
«Muertes por headshot», «Por operador rival» con 6 filas y Rook primero (39 muertes con dato, 28 %, +3).

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Idea D22 en `ALCANCE.md` (color de la diferencia según la muestra).

## Que gana quien usa la app

En Duelos, de tus muertes a manos de cada operador rival, que % fueron
headshot, al lado de tu % general: que operadores te enganchan la cabeza mas
que el resto, y contra cuales te asomas expuesto. Es el segundo tramo de la
137 (Muertes por headshot, por lado y contra tus compañeros), que da el
numero general; este lo parte por el operador que te mato. Implementar
despues de #137.

## Criterios de aceptacion

- [x] Por operador rival que te mato (el operador de su fila en esa ronda,
      `op_rival` de `_solo_rivales`, como **Operador rival** de
      `metricas.md`): `deaths`, `with_data` (`headshot` no nulo),
      `headshots` y `pct` = headshots / with_data, con las reglas de la 137
      (sin teamkills ni bajas sin autor; un `headshot` nulo cuenta como
      muerte y no entra en el %). Test con dos operadores y una muerte sin
      dato.
- [x] Cada fila trae tambien la diferencia en puntos contra tu % general
      (el `total` de *Tú* de la 137, con los mismos filtros). Test.
- [x] Muestra minima con el selector "Muestra mínima" de Duelos
      (`min_duels`) sobre `with_data`, como la tabla *Por operador rival*:
      debajo la fila no sale. Test en el borde (n - 1 y n).
- [x] Los filtros globales aplican sobre tu fila de la ronda; test con
      filtro de lado.
- [x] Se ve en Duelos, dentro o debajo del panel "Muertes por headshot",
      como tabla Operador / Muertes con dato / % headshot / vs. tu %; sin
      filas, una nota. e2e con `seed_demo`, numeros de la API y consola
      limpia. Fila nueva en `docs/metricas.md`.

## Fuera de alcance

- Señal del Coach ("te enganchan la cabeza contra X").
- Partirlo por mapa o por tu operador.
- Las muertes de tus compañeros por operador rival.

## Diseno e Implementacion

(arquitecto 20261118T1211Z-cMNRUxv; dev 20261223T1646Z-r6it01) `headshot_deaths_by_operator` despues de
`headshot_deaths`, clave `headshot_operators` en `/api/duels/` con `min_duels`, tabla dentro del panel. Desvios: la
tabla se esconde cuando no hay muertes **tuyas** con dato, y el e2e prueba el selector con `?map=bank` porque en el
seed los 6 operadores pasan de 10. El detalle, en `git log` de esta ficha.

## Revision 2026-12-23 sobre 8e6543ff

(revisor 20261223T1652Z-r6it02) Aprobar. 1 LOW sin corregir: dos encabezados «Por operador rival» en la pagina.
Sumo 4 tests, uno por una mutacion que sobrevivia (el orden).

## QA 2026-12-23 sobre 975a2c57

(qa 20261223T1717Z-r6it05) Bases propias en el scratchpad: vacia, `seed_demo` y una
armada con `factories.py` (muertes sin dato, operador vacio, teamkill, baja sin
autor, muerte de un compañero, ronda sin bajas, partida de un jugador y un rival que
en otra ronda fue compañero). `runserver` en el 8101.

- [x] **Conteo:** recuento propio del feed en Python contra la API en las tres bases,
      sin filtro, Ataque y Defensa: 9 de 9 iguales. En la de factories: Jäger 4
      muertes, 3 con dato, 2 headshots = 66.7 %; Thermite 3 / 1 / 1 = 100 %; la base,
      11 / 8 / 4 = 50 % (con el operador vacio, sin teamkill ni baja sin autor).
- [x] **Diferencia:** Rook 11/39 = 28.2 %, tu total 43/173 = 24.9 %, +3.3. La base es
      el Total de *Tú* de `headshot_deaths` en los 9 casos.
- [x] **Muestra minima:** `min_duels=1` da 3 filas y el default 2 (Thermite tiene 3
      muertes y 1 con dato). En la pagina con 10: «Ningún operador rival llega a 10
      muertes con dato con estos filtros.»
- [x] **Filtros:** Ataque 98 + Defensa 75 = 173. Con `min_duels=-1`, `foo` y 21
      nueves, `until=foo`, `days=99999999999`, `operator=%00`, `map=noexiste` y
      vacios: todo 200 y sin traceback; vecinos igual.
- [x] **Panel y `metricas.md`:** en Chromium a 1280, 640 y 375 px, numeros de la API,
      sin desborde de la pagina, consola limpia y CSV con lo que se ve. Las dos filas de
      `metricas.md` se contrastaron frase por frase con el codigo y el selector (3, 5, 10).

**Mutacion** (codigo restaurado despues): headshot falso como headshot, 8 tests en
rojo; una fila para el operador vacio, 1; `diff` al reves, 2; el aviso en 30, 1 de
vitest.

**Accesibilidad:** 0 Critical, 0 Major. Encabezados que ordenan con Enter y dicen
`aria-sort`; foco de 2 px; a 375 px cada tabla es una region con nombre propio.
Contraste minimo 4.61:1 (chip rojo); la diferencia lleva signo, no solo color. Minor:
los dos encabezados «Por operador rival» que ya anoto la revision.

**Datos:** denominador = muertes con dato, `n` a la vista, sin promedio de promedios,
`None` sin dato. Chunk inicial 203.89 kB, sin cambio.
Sin migracion, parser, Electron ni `.ps1`: nada que verificar en el PC.

`verificar.sh`: VERDE 975a2c57b (1515 tests backend, 521 vitest, 168 e2e).

Skill de turno (skillsf99): data-visualization. El color tiene que codificar el dato: el
chip pinta ±1 punto de rojo o verde igual que ±20, tambien con muestra chica (lo mismo
en «Rondas contra cada operador», ya en dev): idea D22 en `ALCANCE.md`, no frena.
Skills del repo: accessibility-review (0 Critical, 0 Major, 1 Minor), design-critique (idea D22), validate-data (11/39, 43/173, 2/3 y 4/8 recalculados), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente: 5 criterios VERIFIED)

## Para el humano

(nada)
