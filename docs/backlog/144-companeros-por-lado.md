# 144. Compañeros por lado

estado: entregado
candado: -
rama: claude/equipo-dev/144-companeros-por-lado
tipo: funcionalidad
epica: escuadra
area: fullstack
prioridad: 3
fuente: ALCANCE.md C10
archivos: backend/replays/analytics/aggregates.py, backend/replays/views.py, backend/tests/test_companeros_por_lado.py, frontend/src/companerosPorLado.js, frontend/src/companerosPorLado.test.js, frontend/src/pages/Teammates.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0104Z-choi73m, arquitecto 20261223T1646Z-r6it01, dev 20261223T1803Z-r6it10, revisor 20261223T1906Z-r6it12, qa 20261223T1929Z-r6it14, release 20261223T1929Z-r6it14

## PR

Titulo: `[equipo-dev][fullstack] Compañeros por lado: con quién te va bien atacando y con quién defendiendo`

### Que cambia

En Compañeros, el panel Sinergia suma la tabla «Por lado»: con cada compañero habitual, tu winrate de ronda y tu rating en
ataque y en defensa, con las rondas al lado, y una línea con tus números generales de cada lado para comparar. Un dúo que
funciona atacando y se hunde defendiendo ya no queda escondido en el promedio.

### Por que esto y no otra cosa

Ficha 144 (épica escuadra, idea C10 de `ALCANCE.md`). Hasta ahora había que poner el filtro de lado y comparar dos pantallas
a ojo. Va en una tabla aparte y no en seis columnas más de Sinergia, que en el teléfono ya se desplaza; el CSV de compañeros
no cambia.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega; sobre f5a21387d, mismo código sin la 145, 1568 tests
  backend, 550 vitest y 180 e2e.
- Tests nuevos: `tests.test_companeros_por_lado` (13: tu lado, rondas sin lado, mismo total que Sinergia, el rating es el
  tuyo, sin duplicar por el cruce, rivales, cambio de nick, muestra chica en el borde, filtro de lado, sin datos, tres
  consultas, CSV), `companerosPorLado.test.js` (7) y el e2e «Compañeros muestra la sinergia por lado».
- QA: 8 celdas recalculadas a mano, iguales a la API; bordes de la API con base sembrada y vacía, todo 200; Chromium a 1280
  y 375 px con contraste mínimo 5,71:1 y orden con el teclado; tres mutaciones, todas con tests en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=0 hallazgos [revisor] · verificación=PASS [qa]. Todas en pasada propia, sin
  subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  accessibility-review, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Sin migración ni `recompute`. Tres consultas más en `/api/teammates/`. Partir por lado deja la mitad de la muestra: cada celda
lleva sus rondas y un `*` si no llega al mínimo elegido. No entra el lado por compañero en su perfil.

### Como probarlo en 2 minutos

`cd backend; python manage.py seed_demo; python manage.py runserver`, abrir `http://127.0.0.1:8000/companeros`, panel
«Sinergia»: «Por lado» con 3 filas; Nico con `100% (60)` en ataque y `0% (42)` en defensa (la demo gana todo lo que ataca y
pierde lo que defiende). Con «50+ rondas», su defensa lleva `*`.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

En Compañeros, tu winrate de ronda y tu rating con cada compañero habitual
partidos en ataque y defensa, en la misma tabla: hay duos que funcionan
atacando y se hunden defendiendo, y el numero junto los esconde. Hoy hay que
poner el filtro de lado y comparar dos pantallas a ojo.

## Criterios de aceptacion

- [ ] El agregado de sinergia (`teammate_synergy` o una vecina) devuelve
      por compañero, ademas del total, `attack` y `defense` con
      `rounds`, `won`, `winrate` y `rating` de tus rondas con el en ese
      lado (el lado de tu fila, `RoundPlayer.side`). Test con un compañero
      con 3 rondas de ataque ganadas y 2 de defensa perdidas.
- [ ] La suma de rondas de ataque y defensa de un compañero es su total
      menos las rondas de lado vacio. Test.
- [ ] Los filtros globales aplican igual que hoy; con el filtro de lado
      puesto, la columna del otro lado queda en 0 y la UI la muestra como
      `—`. Test de API con `side=Attack`.
- [ ] En la pagina Compañeros, columnas por lado (o un selector Total /
      Ataque / Defensa en la tabla) con aviso de muestra chica por lado,
      con el mismo corte de rondas que la tabla ya usa. e2e con
      `seed_demo`: los numeros de un compañero salen de la API y la consola
      queda limpia.
- [ ] La fila de Compañeros en `docs/metricas.md` dice como se parte por
      lado.

## Fuera de alcance

- Lado por compañero en su perfil (`/jugadores/<id>`).
- Grupos exactos de compañeros (C1).
- Cambiar el minimo de rondas de la tabla.

## Diseno

(arquitecto 20261223T1646Z-r6it01; el detalle, en `git log`) Funcion vecina de `teammate_synergy`, que alimenta un CSV y no
cambia. El rating es el tuyo, contra el mismo 1.00 del resto de la app. Tu numero por lado va como referencia porque atacar
y defender tienen winrates de base distintos; sin veredicto por fila, por la muestra.

## Implementacion

(dev 20261223T1803Z-r6it10) `teammate_synergy_by_side`, la clave `synergy_by_side` en `/api/teammates/`,
`companerosPorLado.js`, la tabla dentro de Sinergia y dos filas de `metricas.md`. Desvios: los puntos se suman y se dividen
al final (mismo numero que `Avg`); el minimo de la nota al pie sale de la respuesta y no del selector.

## Revision 2026-12-23 sobre 6b950e6a

(revisor 20261223T1906Z-r6it12) Veredicto: aprobar, sin hallazgos. Recuento propio sobre 40 bases al azar: 600 de 600 iguales.

## QA 2026-12-23 sobre f5a21387d

(qa 20261223T1929Z-r6it14; pasada propia, sin subagentes) **Todo pasa: `aprobado`.**

`verificar.sh`: VERDE f5a21387d (1568 tests backend, 550 vitest, 180 e2e), con `origin/dev` ef0fb04b dentro.

Base de prueba: `migrate`, `seed_demo` y encima un script del scratchpad con `factories.py`: tus resultados al azar, 12
rondas tuyas sin lado, 40 filas de companeros pasadas al rival, una partida excluida, una partida con un solo jugador y
un segundo «Nico» con otro `profile_id`.

- **Agregado por lado (criterios 1 y 2):** recalculado a mano en Python, ronda por ronda, contra `/api/teammates/?min_rounds=1`:
  8 celdas, 0 distintas. Chamo en ataque 99 rondas, 49 ganadas, 49.5 %, rating 1.05; Seba en defensa 73, 36, 49.3 %, 0.92.
  El total es ataque + defensa + las rondas sin lado (Chamo: 180 = 99 + 71 + 10). Los dos «Nico» salen en filas separadas.
- **Filtros (3):** `curl` con base vacia y sembrada, los 22 en 200: `side=Attack` (defensa en 0), `side=Defense&min_rounds=50`,
  `until=foo`, `page=-1`, `min_rounds=` y `-3` (vuelve 1), `map=`, `operator=Ash`, `session=0`, `site=x`. Vecinos
  `/api/sessions/` y `/api/export/?table=teammates` en 200. Ningun 500 en el log.
- **Panel (4):** Chromium a 1280 y 375 px con «50+ rondas»: la tabla, la linea «Tú, con todos», `44% (34)*` y su nota al pie;
  CSV `companeros-por-lado` con los mismos textos; consola limpia.
- **`metricas.md` (5):** la fila dice lo que hace el codigo (lado de tu fila, minimo sobre el total, ronda sin lado).
- **Mutaciones:** `>=` por `>` en el corte (10 fallos), rondas sin lado fuera del total (1), ganadas sin filtrar (3).
- **Peso:** el chunk inicial no cambia por la ficha: todo entra en `Teammates`, que se carga aparte (20 KB).

Skills del repo: accessibility-review (0 Critical, 0 Major: contraste minimo 5,71:1, orden con Enter y `aria-sort`, foco visible, `h3` bajo el `h2` del panel, a 375 px la pagina no desborda y la tabla es una region enfocable con nombre), validate-data (sin division por cero: `—`; suma de puntos sobre rondas y no promedio de promedios; `n` en cada celda; 8 valores recalculados), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente)

## Para el humano

(nada)
