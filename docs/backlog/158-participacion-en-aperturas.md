# 158. Cuantas veces te metes en el primer duelo

estado: entregado
candado: -
rama: claude/equipo-dev/158-participacion-en-aperturas
tipo: funcionalidad
epica: operadores
area: fullstack
prioridad: 3
fuente: ALCANCE.md O4 ([Refrag, rating explicado](https://refrag.gg/blog/refrag-rating-explained/))
archivos: frontend/src/participacionAperturas.js, frontend/src/participacionAperturas.test.js, frontend/src/pages/Operators.jsx, frontend/e2e/humo.spec.js, backend/tests/test_aggregates.py, docs/metricas.md, frontend/src/styles.css
turnos: po 20261222T1331Z-ci46UgC, arquitecto 20261223T1906Z-r6it12, dev 20261223T2027Z-r6it18, revisor 20261223T2121Z-r6it20, qa 20261223T2139Z-r6it24, release 20261223T2139Z-r6it24

## PR

Titulo: `[equipo-dev][fullstack] Operadores: en cuántas de tus rondas entras al primer duelo`

### Que cambia

En Operadores, la tabla de cada lado suma la columna **En la apertura**: en qué porcentaje de tus rondas con ese operador
estuviste en el primer duelo, ganado o perdido, y cuántas son («36% (14)»). Queda a la izquierda de «Aperturas», que dice
cuántas de esas ganaste. Sobre cada tabla, una frase da el total del lado. Así se ve con qué operador entras y con cuál anclas.
Con menos de 12 rondas la celda lleva `*` y una nota al pie lo explica.

### Por que esto y no otra cosa

Ficha 158, idea O4. La app decía cuántas aperturas ganas, no cuántas veces te metes, aunque la API ya calculaba el dato.
Descartado: color o diferencia contra el lado, porque entrar más no es mejor ni peor; y ocultar los operadores con pocas rondas.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega, corrido antes del merge; en la QA, sobre 62e7aa986, 1597
  tests backend, 573 vitest y 183 e2e.
- Tests nuevos: `test_participacion_en_aperturas_por_operador` (4 rondas: 50 % y 1 de 2; sin aperturas, 0 %),
  `participacionAperturas.test.js` (10: redondeo, 11 y 12 rondas, total ponderado, singular) y el e2e «Operadores muestra
  cuánto entras en la apertura».
- QA: 10 de 10 filas iguales a SQL directo en dos bases; 15 consultas con parámetros borde en tres bases, sin errores; teclado,
  contraste (mínimo 5,71:1) y ancho de 1440 a 320 px; cinco mutaciones en rojo.
- OMC: revisión=0 hallazgos [dev] · revisión=1 hallazgo LOW [revisor] · verificación=PASS [qa]. Todas en pasada propia, sin
  subagentes.
- Skills del repo: statistical-analysis, testing-strategy, test-driven-development, modern-web-guidance, ux-copy,
  accessibility-review, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend, un test y docs: sin migración, `recompute` ni dependencias. Las cabeceras de esas dos tablas ahora pueden partirse
en dos líneas, para que la última columna entre a 1440 px; a 1280 px la tabla se desplaza, como ya pasaba. Detalle menor
conocido: la celda redondea un valor ya redondeado y puede diferir en 1 punto de la frase de arriba (5 de 11: «46%» y «45%»).
No entra la misma cuenta por mapa (idea O20).

### Como probarlo en 2 minutos

1. `cd frontend; npm run build` y `cd backend; python manage.py runserver`.
2. Abrir `http://127.0.0.1:8000/operadores`: la frase sobre Ataque y Defensa, y la columna «En la apertura».
3. Clic en su cabecera: ordena por participación.
4. Elegir un período corto en «Periodo»: los operadores con menos de 12 rondas llevan `*`.

### Para el humano

Nada.

### Candidatos descubiertos

Ideas en `ALCANCE.md`: un solo componente para el aviso de muestra chica, hoy copiado en varias pantallas, y que las tablas de
Operadores entren a 1280 px.

## Que gana quien usa la app

Saber en que porcentaje de tus rondas estuviste en el primer duelo (lo ganaste o lo perdiste), por lado y por operador: separa el operador con el que entras del que juegas de ancla. Hoy la app dice cuantas aperturas ganas, no cuantas veces te metes.

## Criterios de aceptacion

- [x] Por lado y por operador: rondas jugadas, rondas con apertura (`opening_kill` o `opening_death` en tu `RoundPlayer`), participacion (rondas con apertura / rondas jugadas) y, de esas, cuantas ganaste (`opening_kill`). Calculado sobre las filas ya importadas, sin columnas nuevas ni migracion, con los filtros globales.
- [x] Se muestra en Operadores: una columna «En la apertura» (participacion) en la tabla de operadores por lado, o un panel propio si la tabla ya no admite columnas (lo decide el Arquitecto); con la muestra minima de operador de `docs/metricas.md`.
- [x] Una ronda en la que no jugaste o sin bajas cuenta en el denominador como jugada sin apertura; un teamkill como primera baja sigue la regla que ya usan `opening_kill` y `opening_death` (no se redefine).
- [x] Test de backend con un fixture de un operador con 4 rondas: 1 apertura ganada, 1 perdida y 2 sin apertura, que fije 50 % de participacion y 1 de 2 ganadas; vitest o e2e que vea la columna o el panel con `seed_demo`.
- [x] Fila nueva en `docs/metricas.md` («Participacion en aperturas»).

## Fuera de alcance

- La misma cuenta por mapa (idea O20 de `ALCANCE.md`).
- Clasificar el rol de la ronda (O2) o tocar el rating.
- Cambiar como se decide la apertura (`pydissect/stats.py`).

## Diseno

(arquitecto 20261223T1906Z-r6it12) Solo frontend y docs: `derive()` ya mandaba `opening_duels` y `opening_duel_rate`. Regla:
rondas con `opening_kill` u `opening_death` tuyo / rondas jugadas con ese operador en ese lado; el total del lado es suma sobre
suma, nunca promedio de porcentajes. Bajo 12 rondas, `*` y nota; sin color. Detalle completo en `git log` de esta ficha.

## Implementacion

(dev 20261223T2027Z-r6it18) El diseno completo. Desvios: `.cabeceras-partibles` en `styles.css` (la tabla cortaba la ultima
columna tambien a 1440 px), el singular de la frase con un solo duelo y `title` en el `*`. `verificar.sh`: VERDE 310a64137.

Skills: click-path-audit. Skills del repo: test-driven-development, modern-web-guidance, ux-copy, verification-before-completion.
OMC: plan=— · revisión=0 hallazgos (pasada propia) · verificación=—

## Revision

(qa 20261223T2121Z-r6it20 en su fallback, sobre 248631a7) Veredicto: aprobar. Un hallazgo LOW, sin corregir: la celda redondea
dos veces y la frase una, asi que pueden diferir en 1 punto; es el redondeo de toda la app.

Skills: create-viz. Skills del repo: verification-before-completion.
OMC: plan=— · revisión=1 hallazgo LOW (pasada propia en dos ejes) · verificación=—

## QA

### QA 2026-12-23 sobre 62e7aa98 (qa 20261223T2139Z-r6it24)

`verificar.sh`: VERDE 62e7aa986 (1597 tests backend, 573 vitest, 183 e2e).

**Tres bases con `runserver` propio.** Vacía; `seed_demo`; y una de borde con `factories.py`: 11 rondas de Ash (5 en la
apertura), 12 de Thermite sin ninguna, una partida de un solo jugador con una ronda sin bajas, un rival con tu mismo nick que
abre la ronda, una ronda con operador desconocido y una partida excluida con aperturas.

**Criterio -> evidencia:**
1. Rondas, aperturas, participación y ganadas por lado y operador. `/api/operators/?min_rounds=1` contra SQL directo sobre
   `replays_roundplayer`: 10 de 10 filas iguales (6 de `seed_demo`, 4 de borde). A mano: Zofia 14/39 = 35,9 % y 9/14 = 64,3 %;
   Ash 4/39 = 10,3 %. El rival homónimo y la partida excluida no suman; ninguna fila tiene los dos lados de la apertura. Cumple.
2. Columna y muestra mínima, en Chromium: Ash (11 rondas) «46% (5)*» y Thermite (12) «0% (0)» sin asterisco; la nota del pie
   aparece solo si hay alguno. Con `?operator=`, `?side=` y `?map=border` la nota del lado es la suma de sus filas. Cumple.
3. Ronda sin bajas en el denominador: Mute «50% (1)*» con 2 rondas. El teamkill no se redefine: `metrics.py` no está en el
   diff y `test_un_teamkill_de_apertura_sigue_siendo_apertura` pasa. Cumple.
4. Test de 4 rondas (50 % y 1 de 2), vitest y e2e: en la corrida de arriba. Cumple.
5. Filas en `metricas.md`: numerador, denominador, total ponderado y rondas excluidas coinciden con lo medido. Cumple.

**Parámetros borde** sobre `/api/operators/` en las tres bases (`until=foo`, `since=foo`, `page=-1`, `min_rounds=-1` y `abc`,
filtros vacíos, `side=Nada`, `session=foo`, `days=99999999999`): 200, sin errores en el log. `/api/export/?table=operators`, 200.

**Mutaciones** (todas caen y se deshicieron): `Math.floor` en la nota, `opening_duels` por `opening_kills` en las ganadas, raya
en vez de 0 %, la suma desde 1, y `_pct(duels, duels)` en el servidor.

**Accesibilidad:** 0 Critical, 0 Major. El botón de la columna se alcanza con Tab, foco de 2 px, Enter y Espacio ordenan y
`aria-sort` cambia; contraste de nota y cabecera 5,71:1, celda y `*` 14,17:1. De 1440 a 320 px se desplaza la tabla (región
enfocable) y nunca la página. A 1280 px la tabla se pasa 83 px; sin la columna ni el CSS de la ficha ya se pasaba 65.
CSV: «36% (14)», sin `*`. Consola limpia.

**Peso:** `index` de JS igual que en dev (204 605 bytes), CSS +112 bytes, `Operators` 11 275 -> 12 536 (se carga aparte).

El hallazgo LOW de la revisión se ve («46% (5)» en la celda; 5/11 es 45,45 %): es el redondeo de toda la app y no frena.

Skills: tech-debt (de turno, skillsf99: el aviso de muestra chica está copiado en nueve `*` y una docena de notas, con y sin
`title`; prioridad 16 de su escala, va a `ALCANCE.md`, no a esta ficha).
Skills del repo: accessibility-review (0 Critical, 0 Major), validate-data (10 filas recalculadas; ponderado, sin división por
cero, con su `n`), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS (pasada propia con la receta 3, sin subagente; 5 de 5 VERIFIED)

## Para el humano

(nada)
