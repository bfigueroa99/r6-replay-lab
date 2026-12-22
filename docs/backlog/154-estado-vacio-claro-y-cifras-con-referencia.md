# 154. Estado vacio claro y cifras con referencia

estado: entregado
candado: -
rama: claude/equipo-dev/154-estado-vacio-claro-y-cifras-con-referencia
tipo: funcionalidad
epica: -
area: frontend
prioridad: 1
fuente: bfigueroa99/r6-replay-lab#151 (estudio de UX R6-6 y R6-8)
archivos: frontend/src/tonoKpi.js, frontend/src/tonoKpi.test.js, frontend/src/pages/Dashboard.jsx, frontend/src/pages/Duelos.jsx, frontend/src/components/ui.jsx, frontend/e2e/humo.spec.js, frontend/src/styles.css, docs/metricas.md
turnos: po 20261221T2020Z-crmpqE6, arquitecto 20261222T0159Z-ciYoKui, dev 20261222T0249Z-c94dc9R, revisor 20261222T0302Z-c6mrFb2, qa 20261222T1125Z-cS1oMMZ, release 20261222T1125Z-cS1oMMZ

## PR

**[equipo-dev][frontend] Estado vacio claro y cifras con referencia**

### Que cambia

Quien abre la app por primera vez ve un titulo que dice que todavia no hay replays, que la app lee la carpeta `MatchReplay` (se detecta sola) y un enlace a Ajustes para cambiarla; los dos botones dicen lo mismo, «Importar replays». Cada tarjeta en verde o rojo del Inicio y de Duelos lleva ademas ▲/▼ y, para lector de pantalla y al pasar el mouse, desde que valor es buena o mala (WCAG 1.4.1).

### Por que esto y no otra cosa

Ficha 154, del estudio de UX (R6-6 y R6-8). Refs bfigueroa99/r6-replay-lab#151. Se descarto mostrar la referencia como texto visible (la tarjeta crecia y cambiaba los `sub` que afirma el e2e) y cambiar los umbrales (fuera de alcance).

### Como se probo

- `check.sh` (con `verificar.sh`): ver la linea VERDE del commit de entrega en `## QA` y el comentario del merge.
- Tests nuevos: `tonoKpi.test.js` (8: bordes 55/54.9 y 42/42.1, nulo, Duelos 50/40, referencias en % y decimales, factores K/D, KPR y sin trade); e2e «el Inicio vacio dice que es MatchReplay y donde se cambia» y «cada tarjeta con color dice su referencia sin depender del color».
- QA en Chromium sobre base vacia y sembrada: h1, enlace a Ajustes por teclado, ▲/▼ y referencia en las 10 tarjetas con color, camino rojo forzado, contraste 6.01:1 y 4.55:1, consola limpia; mutaciones (4 de 4 caen); winrate y K/D recalculados en SQL iguales a la API.
- OMC: diseno `plan=— · revisión=— · verificación=—`; implementacion `plan=— · revisión=2 MEDIUM y 4 LOW (3 arreglados) · verificación=—`; revision `plan=— · revisión=4 LOW (0 arreglados, confirmados) · verificación=—`; QA `plan=— · revisión=— · verificación=PASS`.
- Skills del repo: ux-copy, accessibility-review, testing-strategy, test-driven-development, omc, validate-data, verification-before-completion.

### Riesgos y lo que no entra

Solo frontend: sin migracion, recompute ni backend. El chunk inicial crece 945 B (0.47 %). Queda igual: el color se decide con el valor sin redondear (54.7 se ve «55%» sin color; anotado en `metricas.md`) y «Balance» de Jugador, que ya lleva su signo. Glosario de metricas: ficha 156.

### Como probarlo en 2 minutos

1. `cd frontend; npm run build`, luego `cd ../backend; python manage.py runserver`.
2. Con la base vacia (o una carpeta de replays sin `.rec`), `/` muestra «Todavía no hay replays importados», el parrafo con `MatchReplay` y el enlace a Ajustes.
3. Con datos, en `/` y `/duelos`, cada cifra en verde o rojo lleva ▲ o ▼, y al pasar el mouse dice «verde desde …, rojo hasta …».

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

Quien abre la app por primera vez entiende que es `MatchReplay` y donde se cambia, sin dos botones casi iguales; y una cifra en rojo o verde dice desde que valor es buena o mala, no solo con el color.

## Criterios de aceptacion

- [x] `EmptyState`: titulo `h1` y texto que explica `MatchReplay` con enlace a Ajustes.
- [x] Un solo texto para importar: los dos botones dicen «Importar replays».
- [x] Toda tarjeta con color lleva ▲/▼ y su referencia (lector y `title`); vitest de la regla.
- [x] e2e: pagina vacia con `h1` y enlace a Ajustes; tarjetas con color con su marca y referencia.

## Fuera de alcance

- Glosario y ayudas de cada metrica (ficha 156). Cambiar los umbrales de color.

## Historia

Diseno (arquitecto 20261222T0159Z-ciYoKui), implementacion (dev 20261222T0249Z-c94dc9R, con desvios: «Muertes sin trade» con referencia al reves, `.empty-state h1` en `styles.css`, `55%` sin espacio), revision (revisor 20261222T0302Z-c6mrFb2: aprobar, 4 LOW sin arreglar a proposito) y QA (qa 20261222T1125Z-cS1oMMZ, aprobado, verificacion PASS): el detalle completo esta en `git log` de esta rama (commit `Prueba: 154 ... (aprobado)`, 5fba949).

## Para el humano

(nada)
