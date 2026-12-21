# 136. La prorroga marcada en el detalle de la partida

estado: entregado
candado: -
rama: claude/equipo-dev/136-prorroga-marcada-en-el-detalle
tipo: funcionalidad
epica: revision-de-rondas
area: fullstack
prioridad: 3
fuente: ALCANCE.md F25 (la tira de Partidas, ficha 103, ya corta antes de la prorroga; el detalle no)
archivos: backend/replays/views.py, backend/tests/test_prorroga_en_detalle.py, frontend/src/prorrogaDetalle.js, frontend/src/prorrogaDetalle.test.js, frontend/src/pages/MatchDetail.jsx, frontend/src/styles.css, frontend/e2e/humo.spec.js
turnos: po 20261113T2157Z-cG2vDSe, arquitecto 20261114T0040Z-chQsvnq, dev 20261114T0104Z-choi73m, revisor 20261114T0104Z-cWK4yQD, qa 20261115T0219Z-i32143169, dev 20261207T1839Z-sf5dbine, revisor 20261214T2331Z-cbFs9gF, qa 20261221T2020Z-crmpqE6, release 20261221T2020Z-crmpqE6

## PR

Titulo: `[equipo-dev][frontend] La prorroga marcada en el detalle de la partida`

### Que cambia

En el detalle de una partida, las rondas de prorroga llevan un borde
punteado y "· prórroga" en su nombre accesible, y un separador "Prórroga"
aparece una vez antes de la primera, como ya hace la tira del listado de
Partidas. `/api/matches/<id>/` suma `overtime` por ronda (la regla de la tira).

### Por que esto y no otra cosa

Ficha 136 (ALCANCE.md F25). Se descarto un `aria-label` (pisaba "R4 ATK" y
rompia label-in-name) y un separador como `.round-tab` (lo contarian las
flechas y el e2e).

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE sobre el commit de entrega (ver el
  comentario del merge), y VERDE 244d16026 en la QA: 1441 tests backend, 468
  vitest, 124 e2e.
- Tests nuevos: `test_detalle_marca_las_rondas_de_prorroga`,
  `test_detalle_sin_prorroga_las_marca_todas_false`,
  `test_overtime_del_detalle_coincide_con_la_tira_del_listado`;
  `prorrogaDetalle.test.js` (corte una vez, marca por ronda, vacio, sin
  `overtime`); e2e del detalle sobre el seed sin corte ni `overtime`.
- Verificacion manual (QA 2026-12-21): base sembrada con 5 partidas de borde,
  curl y Chromium: corte, nombres, teclado, `#ronda-N` y contraste (borde
  5,71:1, texto 5,71:1).
- OMC: plan=— · revisión=2 LOW (0 arreglados, confirmados) · verificación=PASS
- Skills del repo: test-driven-development, testing-strategy, ux-copy,
  modern-web-guidance (`visual-design/color.md`), accessibility-review,
  verification-before-completion.

### Riesgos y lo que no entra

Sin migracion ni `recompute`. Ningun test dibuja la prorroga en un navegador
(el seed no la tiene; sumarla mueve los numeros del e2e). Quedan comentarios
con ñ (LOW de la revision). Metricas de prorroga: ficha 127.

### Como probarlo en 2 minutos

```
cd backend; python manage.py test tests.test_prorroga_en_detalle
cd frontend; npx vitest run src/prorrogaDetalle.test.js
cd backend; python manage.py runserver   # abrir una partida con prorroga: separador una vez, R de prorroga punteadas
```

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

En el detalle de una partida, las rondas de prorroga llevan una marca y un
separador antes de la primera, como ya hace la tira de rondas del listado de
Partidas: hoy en el detalle una ronda de prorroga se lee como una mas y no se
ve donde termino el tiempo reglamentario.

## Criterios de aceptacion

- [x] `/api/matches/<id>/` devuelve en cada ronda `overtime` (`true` si
      `Round.overtime_number > 0`), la misma regla que la tira de
      `/api/matches/`. Test Django con una partida de 3 rondas normales y 2 de
      prorroga, y otro sin prorroga (todas `false`).
- [x] En el detalle, la lista o pestañas de rondas muestran un separador
      (texto "Prórroga") antes de la primera ronda de prorroga y cada ronda de
      prorroga con una marca visible y nombre accesible que diga "prórroga".
      Logica pura en un helper con vitest (sin prorroga no hay separador; el
      separador va una sola vez).
- [x] La tira o el selector de ronda siguen funcionando con teclado igual que
      antes (las flechas no se detienen en el separador). Test vitest o e2e.
- [x] e2e: `seed_demo` no tiene prorroga; el e2e abre un detalle del seed y
      verifica que no aparece el separador y la consola queda limpia.

## Fuera de alcance

- Cambiar la tira de Partidas (ya lo hace).
- Metricas de prorroga nuevas (ficha 127, Tendencias).

## Resumen de etapas

- Diseno (arquitecto 20261114T0040Z-chQsvnq): `overtime` en el dict de cada
  ronda de `match_detail` (regla de la tira); helper `pestanasDeRondas`; un
  `span.round-tabs-corte` fuera de los `.round-tab`; `.round-tab.overtime`
  punteada. Sin migracion, sin POST.
- Implementacion (dev 20261114T0104Z-choi73m; correccion dev
  20261207T1839Z-sf5dbine): el diseno sin desvios; despues, borde de
  `.round-tab.overtime:not(.active)` en `--muted` por el hallazgo de QA
  (WCAG 1.4.11).
- Revision 2026-12-14 sobre 95ece7c (revisor 20261214T2331Z-cbFs9gF):
  aprobar, 2 LOW sin arreglar (comentarios con ñ; ningun test dibuja la
  prorroga en un navegador).
- QA 2026-11-15: con hallazgos (borde 1,26:1). QA 2026-12-21 sobre 244d160
  (qa 20261221T2020Z-crmpqE6): aprobado; borde 5,71:1, teclado, nombres,
  corte en 5 partidas de borde, mutaciones caen, omc-verifier PASS.
- Release 20261221T2020Z-crmpqE6: entrega. El detalle de cada etapa esta en
  `git log` de esta rama.

## Para el humano

(nada)
