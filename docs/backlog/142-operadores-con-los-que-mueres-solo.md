# 142. Operadores con los que mueres solo

estado: entregado
candado: -
rama: claude/equipo-dev/142-operadores-con-los-que-mueres-solo
tipo: funcionalidad
epica: operadores
area: fullstack
prioridad: 3
fuente: ALCANCE.md O9 (`by_operator` ya devuelve `untraded_death_pct` por `derive`, pero la tabla de Operadores no lo muestra)
archivos: backend/replays/analytics/aggregates.py (by_operator), backend/tests/test_operadores_mueres_solo.py, frontend/src/muertesSolo.js, frontend/src/muertesSolo.test.js, frontend/src/pages/Operators.jsx, frontend/e2e/humo.spec.js, docs/metricas.md
turnos: po 20261114T0040Z-chQsvnq, arquitecto 20261221T2046Z-crmpqE6, dev 20261222T0123Z-ciYoKui, revisor 20261222T0245Z-c94dc9R, qa 20261222T0302Z-c6mrFb2, release 20261222T0302Z-c6mrFb2

## PR

Titulo: `[equipo-dev][frontend] Operadores con los que mueres solo`

### Que cambia

La tabla de Operadores suma «Mueres solo»: de tus muertes con ese operador, cuantas nadie vengo
(«90% (de 39)»), y «vs. resto», la diferencia contra tus otros operadores del mismo lado, en verde
si mueres solo menos. Un roamer que te deja morir aislado se ve aunque su K/D cuadre.

### Por que esto y no otra cosa

Ficha 142 (ALCANCE.md O9): el dato ya se guardaba al importar (`RoundPlayer.untraded_death`) y la
API lo calculaba sin mostrarlo. Sin migracion ni `recompute`. El resto va ponderado por muertes y
contado antes de la muestra minima, como Presencia; un promedio de porcentajes se descarto.

### Como se probo

- `check.sh` (con `verificar.sh`): VERDE (ver el sha del merge en el informe), 1472 tests backend, 485 vitest, 130 e2e.
- Tests nuevos: `tests.test_operadores_mueres_solo` (9: resto del lado, ponderado por muertes, nulo
  sin muertes, un solo operador, no mezcla lados, antes de la muestra minima, filtros, export,
  consultas); `muertesSolo.test.js` (7); e2e «Operadores muestra con quien mueres solo».
- QA: API con parametros borde sobre base vacia y sembrada; 6 filas recalculadas a mano iguales a la
  API; Chromium: orden por teclado, foco visible, contraste 5.9:1 y 14.2:1; 4 mutaciones, todas caen.
- OMC: plan=— · revisión=3 LOW (2 arreglados) · verificación=— (implementacion)
- OMC: plan=— · revisión=4 LOW (0 arreglados, confirmados) · verificación=— (revision)
- OMC: plan=— · revisión=— · verificación=PASS (QA)
- Skills del repo: test-driven-development, modern-web-guidance, ux-copy, verification-before-completion (dev); omc, verification-before-completion (revisor); accessibility-review, validate-data, verification-before-completion (QA).

### Riesgos y lo que no entra

Sin migracion, `recompute`, parser ni instalador. El chunk inicial no crece (+0 %). Fuera: la senal
del Coach con este dato y partirlo por mapa. «vs. resto» no muestra sobre cuantas muertes del resto se
calcula (LOW de la revision).

### Como probarlo en 2 minutos

```
cd backend; python manage.py test tests.test_operadores_mueres_solo   # 9 OK
cd frontend; npm run build; cd ../backend; python manage.py runserver
```
Abrir `/operadores`: columnas «Mueres solo» y «vs. resto» al final de la tabla; ordenar por ellas.

### Para el humano

Nada.

### Candidatos descubiertos

Ninguno.

## Que gana quien usa la app

En Operadores, por operador, que parte de tus muertes con el nadie las vengo, contra la misma tasa
con tus otros operadores del mismo lado.

## Criterios de aceptacion

- [x] `/api/operators/` trae `deaths`, `untraded_deaths`, `untraded_death_pct` y `rest_untraded_death_pct` (mismo lado, mismos filtros). Test con dos operadores del mismo lado.
- [x] Un operador sin muertes queda con la tasa nula, no 0 %. Test.
- [x] Columna «Mueres solo» con su `n` y la diferencia contra el resto; ordenable y en el CSV; helper con vitest.
- [x] e2e: la columna aparece sobre `seed_demo` con el valor de la API y la consola limpia.
- [x] Fila **Mueres solo** en `docs/metricas.md`.

## Diseno, implementacion, revision y QA (condensado; el detalle en `git log`)

- Diseno (arquitecto 20261221T2046Z-crmpqE6): resto = (sin trade del lado - fila) / (muertes del lado - fila), antes de `min_rounds`; nulos explicitos; sin consultas nuevas.
- Implementacion (dev 20261222T0123Z-ciYoKui): el diseno completo; desvios: etiqueta «vs. resto», un test de ponderacion de mas, `assertNumQueries` como comparacion de una contra varias filas.
- Revision 2026-12-22 sobre 601e1db (revisor 20261222T0245Z-c94dc9R): aprobar, 4 LOW sin corregir (e2e de «vs. resto» con el mismo redondeo que la pagina; el resto sin su `n`; redondeo repetido en `ContraResto`; la resta de valores redondeados en distinto punto).
- QA 2026-12-22 sobre 5aa5c857c (qa 20261222T0302Z-c6mrFb2): aprobado; verificar.sh VERDE 5aa5c857c; base vacia y sembrada con parametros borde; 6 filas recalculadas iguales; accesibilidad sin Critical ni Major; mutaciones M1-M4 caen; omc-verifier PASS.

## Para el humano

(nada)
