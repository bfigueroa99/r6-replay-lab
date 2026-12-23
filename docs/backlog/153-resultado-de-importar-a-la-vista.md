# 153. El resultado de importar a la vista y anunciado

estado: entregado
candado: -
rama: claude/equipo-dev/153-resultado-de-importar-a-la-vista
tipo: bug
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#150 (estudio de UX R6-4, WCAG 4.1.3)
archivos: frontend/src/importacion.js, frontend/src/importacion.test.js, frontend/src/App.jsx, frontend/src/styles.css, frontend/e2e/humo.spec.js, frontend/e2e/aviso-de-importar.spec.js
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0207Z-ciYoKui, dev 20261222T1954Z-vgn395c, revisor 20261222T2029Z-vpl079i, qa 20261223T1646Z-r6it01, dev 20261223T1746Z-r6it07, revisor 20261223T1803Z-r6it10, qa 20261223T1814Z-r6it11, release 20261223T1814Z-r6it11

## PR

Titulo: `[equipo-dev][frontend] El resultado de importar a la vista y anunciado`

### Que cambia

Al apretar «Importar replays», el resultado aparece en un aviso fijo abajo de la ventana: se ve aunque estés al final de la
página y un lector de pantalla lo anuncia. Se cierra con «Cerrar» y no se va solo, para que un error se pueda leer entero.
Mientras importa, el botón conserva el foco.

### Por que esto y no otra cosa

Ficha 153, hallazgo R6-4 del estudio de UX. Refs bfigueroa99/r6-replay-lab#150. Sin `popover`: el status tiene que estar
siempre en el DOM para anunciarse. Sin cierre por tiempo: un error podría irse antes de leerlo (WCAG 2.2.1).

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (1530 tests backend, 534 vitest, 177 e2e).
- Tests nuevos: `avisoManual` (6 vitest: singular, plural, nada nuevo, errores, `error`, sin conteo);
  `aviso-de-importar.spec.js` (7 e2e: el aviso no tapa el foco, un error largo se cierra con el mouse, el progreso no manda
  otro POST); `el resultado de importar se ve aunque la pagina este abajo` en `humo.spec.js`.
- QA: 5 páginas a 1280 y 390 px, aviso corto y largo, Tab y Shift+Tab: 0 elementos tapados en 40 recorridos; un `.rec` roto
  de verdad; contraste mínimo 12,9:1; tres mutaciones que caen.
- OMC: revisión=1 LOW (1 arreglado) y 0 hallazgos [dev] · 1 MEDIUM (arreglado) y 2 LOW [revisor] · verificación=FAIL y,
  tras el arreglo, PASS [qa]. Todas en pasada propia, sin subagentes.
- Skills del repo: ux-copy, accessibility-review, testing-strategy, modern-web-guidance, test-driven-development,
  systematic-debugging, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend: sin migración, `recompute` ni endpoints. Quedan dos LOW: el aviso no tiene alto máximo (un error de miles de
letras empuja «Cerrar» fuera; una ruta de Windows ronda las 260) y en `/ruleta` con el modo streamer, al cerrar, el foco
cae al `body` porque la barra está oculta.

### Como probarlo en 2 minutos

`cd frontend; npm run build`, `cd ../backend; python manage.py seed_demo; python manage.py runserver`, abrir
`http://127.0.0.1:8000/`, bajar hasta el final y apretar «Importar replays»: el aviso sale abajo al centro; «Cerrar» lo saca.

Verificar en el PC: con NVDA o Narrador, el resultado se anuncia solo.

### Para el humano

Nada que decidir.

### Candidatos descubiertos

Ideas T19 (qué hacer ante un error al importar) y T21 (la barra espaciadora en la Ruleta) en `ALCANCE.md`.

## Que gana quien usa la app

Al apretar "Importar replays" el resultado ("3 partidas importadas", "No había
partidas nuevas para importar.") se ve aunque estes abajo en la pagina, y un
lector de pantalla lo anuncia.

## Criterios de aceptacion

- [x] El aviso de importacion vive en un contenedor fijo a la vista
      (`position: fixed` o junto al boton de la cabecera) con `role="status"`
      (`aria-live="polite"`), presente en el DOM desde el inicio para que el
      anuncio funcione.
- [x] Mientras importa, el boton o el aviso muestra el progreso que ya da
      `/api/import/progress/` (sin endpoints nuevos).
- [x] El aviso dice el conteo con la etiqueta que ya arma `importacion.js`;
      vitest de esa logica si cambia.
- [x] e2e: con la pagina desplazada abajo, apretar Importar sobre una base
      ya importada muestra el aviso dentro del viewport y en un elemento
      `role="status"`; el foco no salta.
- [x] El aviso se puede cerrar o se va solo sin perder lo que dice para
      lectores de pantalla; consola limpia.

## Fuera de alcance

- Cambiar como importa el backend o el vigilante automatico.

## Diseno e Implementacion

(arquitecto 20261222T0207Z-ciYoKui; dev 20261222T1954Z-vgn395c y 20261223T1746Z-r6it07) `avisoManual` en `importacion.js`;
`.aviso-flotante` fijo al final de `main` con el status siempre presente y «Cerrar» fuera de el. Desvios: `aria-disabled` y no
`disabled` en el boton (con `disabled` Chromium soltaba el foco); el alto del aviso se mide con `ResizeObserver` y alimenta
`scroll-padding-bottom` y el relleno del `body`. El detalle, en `git log` de esta ficha.

## Revision

(revisor 20261222T2029Z-vpl079i sobre 6b34428: aprobar, 1 MEDIUM, foco tapado por el aviso, corregido; revisor
20261223T1803Z-r6it10 sobre b61aa0d: aprobar, 2 LOW sin corregir, los de «Riesgos», y un e2e mas)

## QA anterior

(qa 20261223T1646Z-r6it01 sobre 2a32db6: con hallazgos, 2 Major, los dos corregidos: foco tapado y «Cerrar» fuera de la
pantalla con una ruta larga)

## QA 2026-12-23 sobre 48024662

(qa 20261223T1814Z-r6it11; dev aa188215 ya fusionado) Veredicto: aprobado.

`verificar.sh`: VERDE 480246622 en 506s (1530 tests backend, 534 vitest, 177 e2e).

Ejercitado en Chromium (script en el scratchpad) con `runserver` sobre `seed_demo` y sobre una base vacia con una carpeta de
replays con un `.rec` de bytes al azar. Los dos hallazgos de la QA anterior:
- **Foco tapado (2.4.11): arreglado.** `/`, `/partidas`, `/tendencias`, `/duelos` y `/datos`, a 1280x800 y 390x700, aviso corto
  y con la ruta larga, Tab y Shift+Tab: 40 recorridos, 0 elementos tapados enteros.
- **«Cerrar» fuera de la pantalla: arreglado.** En los 20 casos queda dentro de la tarjeta y de la ventana (56x28 px); se cierra
  con el mouse, el foco vuelve a «Importar replays» y el relleno del `body` vuelve a 0.

**Criterios:**
1. Status fijo y en el DOM desde el inicio, vacio: pasa (1280: 360,730 560x54; 390: 16,616 358x68).
2. Progreso: pasa (`mientras importa, el boton dice el avance, conserva el foco y no manda otro POST`).
3. Conteo: pasa. Con el `.rec` roto, sin simular: «No había partidas nuevas para importar. 1 con error: el detalle está en
   Datos.»; con el POST caido, «Error al importar: Failed to fetch».
4. Pagina desplazada abajo: pasa; el aviso se ve y el foco sigue en el boton en los 20 casos.
5. Cerrar: pasa con mouse y con Espacio; el aviso sigue al navegar; dos importaciones seguidas con el mismo resultado vacian
   y rellenan el status, asi que se vuelve a anunciar. Consola limpia.

Accesibilidad: status y boton «Cerrar el aviso» en el arbol; contraste 14,2:1 y 12,9:1; anillo de foco de 2 px con Tab. API:
`GET /api/import/` 405, `POST` sin JSON 415, `matches/?page=-1` y `overview/?until=foo` 200.

Mutacion: sin `scroll-padding-bottom` caen 4 de `aviso-de-importar.spec.js`; sin `min-width` ni `overflow-wrap`, 2; sin la rama
de `job.error`, 1 de vitest. Chunk inicial: 204,48 kB contra 203,89 kB de dev (+0,3 %). Sin migracion, parser ni metricas nuevas.

No se probo con un lector de pantalla de verdad (NVDA o Narrador): queda en «Verificar en el PC».

Skills del repo: accessibility-review (0 Critical, 0 Major), verification-before-completion (salidas de este turno).
OMC: plan=— · revisión=— · verificación=PASS (receta 3, pasada propia: criterios 1 a 5 VERIFIED)

## Verificar en el PC

Con NVDA o Narrador: apretar «Importar replays» y oir el resultado sin mover el foco.

## Para el humano

(nada)
