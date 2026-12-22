# 152. Tablas con scroll desplazables con teclado

estado: entregado
candado: -
rama: claude/equipo-dev/152-tablas-con-scroll-desplazables-con-teclado
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#149 (estudio de UX R6-3, WCAG 2.1.1)
archivos: frontend/src/tablaDesplazable.js, frontend/src/tablaDesplazable.test.js, frontend/src/components/ui.jsx, frontend/src/styles.css, frontend/e2e/tablas-con-teclado.spec.js, frontend/src/components/useTablaDesplazable.js, frontend/src/components/MatrizDuelos.jsx, frontend/src/pages/Comparar.jsx
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0123Z-ciYoKui, dev 20261222T1125Z-cS1oMMZ, revisor 20261222T1219Z-cV7Yoww, dev 20261222T1250Z-cXWXyNq, revisor 20261222T1331Z-ci46UgC, qa 20261222T1532Z-cHyZVjP, release 20261222T1532Z-cHyZVjP

## PR

**[equipo-dev][frontend] Tablas con scroll desplazables con teclado**

### Que cambia

Las tablas que no entran en la pantalla (y la matriz de duelos del detalle) se pueden alcanzar con `Tab` y desplazar con las flechas, con el contorno de foco a la vista y un nombre para el lector de pantalla («Tabla: <titulo>»). Las que entran no suman ninguna parada de Tab, y en el detalle la flecha mueve la tabla sin cambiar de ronda.

### Por que esto y no otra cosa

Ficha 152, del estudio de UX (R6-3; WCAG 2.1.1). Refs bfigueroa99/r6-replay-lab#149. Solo se vuelve enfocable el contenedor que desborda (medido con `ResizeObserver`): un `tabIndex` fijo en las 84 tablas sumaria una parada por tabla, justo lo que la ficha 150 quito. El nombre sale del encabezado mas cercano del panel, para que dos tablas de un mismo panel no se llamen igual.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (ver el comentario del merge); la QA dio VERDE a07bcf56f, 1472 tests backend, 507 vitest, 144 e2e.
- Tests nuevos: vitest de `desborda`, `etiquetaTabla` y `tituloCercano`; e2e (`tablas-con-teclado.spec.js`) a 390 px: la tabla y la matriz se desplazan con las flechas, en el detalle la ronda sigue en R1, contorno de 2 px, nombres distintos en un mismo panel; a 1280 px una tabla que entra no suma parada; y el de borde de la QA: la tabla enfocada que deja de desbordar no pierde el foco y suelta la parada al salir.
- QA en Chromium con axe-core 4.10.3 (solo en el scratchpad): `scrollable-region-focusable` con 0 nodos en 11 rutas a 390 y 1280 px (en dev, 1 en Resumen y 3 en el detalle), sin violaciones nuevas; Tab real llega a la tabla y las flechas la mueven; base vacia limpia; mutaciones 4 de 4 tras el e2e de borde.
- OMC: diseno `plan=— · revisión=— · verificación=—`; implementacion `plan=— · revisión=3 LOW (3 arreglados) · verificación=—`; primera revision `plan=— · revisión=1 HIGH, 1 MEDIUM y 4 LOW (0 arreglados, confirmados) · verificación=—`; arreglo `plan=— · revisión=2 MEDIUM y 2 LOW (3 arreglados) · verificación=—`; segunda revision `plan=— · revisión=0 hallazgos nuevos · verificación=—`; QA `plan=— · revisión=— · verificación=PASS`.
- Skills del repo: modern-web-guidance, systematic-debugging, test-driven-development, accessibility-review, omc, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend: sin migracion, backend ni recompute. Chunk JS inicial +1436 B (+0,71 %). Queda 1 LOW: el nombre de la region no se recalcula si un encabezado cambia de texto sin cambiar de tamano (hoy ninguna tabla lo sufre). Las columnas de cada tabla no cambian.

### Como probarlo en 2 minutos

1. `cd frontend; npm run build`, luego `cd ../backend; python manage.py runserver`.
2. En las herramientas del navegador, 390 px: en el Inicio, `Tab` hasta una tabla ancha: se ve el contorno naranja; flecha derecha la mueve.
3. En el detalle de una partida, `Tab` hasta la matriz de duelos y flecha derecha: la tabla se mueve y la ronda activa no cambia.

### Verificar en el PC

Ventana angosta (o 390 px), Inicio y detalle de una partida: Tab llega a las tablas que no entran, se ve el contorno y las flechas las mueven; en una tabla que entra, Tab pasa de largo.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Quien usa el teclado puede desplazar las tablas anchas (`.table-wrap`) que hoy
solo se mueven con mouse o tactil.

## Criterios de aceptacion

- [x] El contenedor `.table-wrap` de `DataTable` (`ui.jsx`) tiene
      `tabIndex={0}`, `role="region"` y un `aria-label` con el titulo de la
      tabla (o "Tabla" + el titulo del panel), solo cuando la tabla
      desborda o siempre si no se puede medir sin costo (decision del
      Arquitecto, anotada).
- [x] Con el foco en el contenedor, flecha derecha e izquierda desplazan la
      tabla (lo que ya permite `pasoDeTecla`, que deja la flecha a
      `.table-wrap`); en el detalle de partida no cambian de ronda. e2e en
      390 px de ancho.
- [x] axe `scrollable-region-focusable` sin nodos en Resumen y en el
      detalle de una partida a 390 px (QA, Chromium).
- [x] El contorno de foco del contenedor se ve (2 px, como la ficha 150).

## Fuera de alcance

- Cambiar que columnas tiene cada tabla.

## Diseno

(arquitecto 20261222T0123Z-ciYoKui, sobre dev c6a94dd; el detalle, en `git log` de esta rama)
Decision del criterio 1: enfocable solo cuando desborda (`ResizeObserver`, como `Rueda.jsx`); `role="region"`
y `aria-label` «Tabla: <titulo>». `pasoDeTecla` ya cede las flechas dentro de `.table-wrap`. vitest de la
logica pura y cuatro e2e (390 y 1280 px).

Skills del repo: accessibility-review, testing-strategy.
OMC: plan=— · revisión=— · verificación=—

## Implementacion

(dev 20261222T1125Z-cS1oMMZ, sobre dev 95008a6) El diseno completo: `tablaDesplazable.js`, medicion en
`DataTable`, e2e nuevos. Rojo visto antes (3 e2e y vitest). Revision ciega: 3 LOW, arreglados. VERDE
49d4d0c09 (1472, 501, 136).

Skills del repo: systematic-debugging, test-driven-development, accessibility-review, verification-before-completion.
OMC: plan=— · revisión=3 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre 7f3b177

(revisor 20261222T1219Z-cV7Yoww) Corregir -> `con hallazgos`: HIGH `.matriz-scroll` sin teclado en el
detalle a 390 px; MEDIUM regiones con el mismo nombre en un panel; 4 LOW (prueba de «no cambia de ronda»,
contorno repetido dos veces, `Comparar.jsx`, parada tras el blur). VERDE 7f3b17702.

OMC: plan=— · revisión=1 HIGH, 1 MEDIUM y 4 LOW (0 arreglados, confirmados) · verificación=—

## Arreglo de hallazgos 2026-12-22

(dev 20261222T1250Z-cXWXyNq) La medicion paso al hook `useTablaDesplazable` (DataTable, matriz de duelos y
Comparar); nombre del encabezado mas cercano (`tituloCercano`, con el `h2` delante de un `h3`); e2e de la
matriz, de nombres distintos y de la ronda en R1; medida en `blur`. Revision ciega: 2 MEDIUM y 2 LOW, 3
arreglados. VERDE fd8f4d344 (1472, 507, 144).

Skills del repo: test-driven-development, accessibility-review, verification-before-completion.
OMC: plan=— · revisión=2 MEDIUM y 2 LOW (3 arreglados) · verificación=—

## Revision 2026-12-22 sobre 7274b3c6

(revisor 20261222T1331Z-ci46UgC) Aprobar -> `revisado`: los hallazgos de la primera pasada, cerrados uno
por uno. Queda el LOW del titulo que no se recalcula. VERDE 7274b3c6d (1472, 507, 144).

OMC: plan=— · revisión=0 hallazgos nuevos · verificación=—

## QA 2026-12-22 sobre a07bcf56

(qa 20261222T1532Z-cHyZVjP, turno de la rotacion de loops, relevo de chatgpt-glock) Veredicto: `aprobado`.

- `check.sh`: `git show origin/dev:scripts/equipo-dev/verificar.sh | bash -s --` -> VERDE a07bcf56f en
  265s (1472 tests backend, 507 vitest, 144 e2e). La entrega lo repite con dev f6eab4b fusionado y el e2e
  de borde.
- Criterio 3: axe-core 4.10.3 (solo en el scratchpad, no es dependencia) en Chromium sobre `seed_demo`,
  tags wcag2a/2aa/21aa/best-practice, 11 rutas (`/`, `/coach`, `/operadores`, `/companeros`, `/duelos`,
  `/tendencias`, `/partidas`, `/partidas/29`, `/jugadores/1`, `/comparar/29`, `/datos`) a 390 y 1280 px:
  `scrollable-region-focusable` 0 nodos en todas (dev: 1 en `/` y 3 en `/partidas/29` a 390 px); ninguna
  violacion nueva respecto de dev. Todo contenedor que desborda es region con `tabindex=0`; ninguna sobra;
  0 nombres repetidos por pagina.
- Criterios 2 y 4 con Tab real a 390 px: en `/` el Tab 21 llega a «Tabla: Ataque vs defensa», contorno
  `solid 2px`, flechas `scrollLeft` 0 -> 80 -> 0; en `/partidas/29` el Tab 47 llega a «Tabla: Matriz de
  duelos, El rival contra tu equipo», `scrollLeft` 0 -> 6, ronda R1 antes y despues.
- Base vacia (`migrate` sin seed, 8 rutas): sin regiones ni violaciones de esa regla; consola limpia en todo.
- Chunk JS inicial 201644 -> 203080 B (+0,71 %).
- Mutaciones en `useTablaDesplazable.js` contra `tablas-con-teclado.spec.js`: region siempre -> 4 rojo;
  nunca -> 8 rojo; `tituloCercano` con un solo encabezado -> 4 rojo; sin «conservar la parada con el foco
  adentro» -> 9 verde, sin cobertura. La QA suma el e2e de borde «la tabla enfocada que deja de desbordar no
  pierde el foco»: verde, cae con esa mutacion y sin el `blur`; estable (`--repeat-each=3`, 30 verde).
- OMC receta 3 (`omc-verifier`, subagente general con su archivo): PASS, los 4 criterios VERIFIED.

Skills del repo: accessibility-review (2.1.1 y 4.1.2 con axe a dos anchos; 0 Critical, 0 Major en la ficha), verification-before-completion.
OMC: plan=— · revisión=— · verificación=PASS

## Para el humano

(nada)
