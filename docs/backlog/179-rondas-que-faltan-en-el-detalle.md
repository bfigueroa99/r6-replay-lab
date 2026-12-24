# 179. El detalle de la partida dice que rondas le faltan

estado: disenado
candado: -
rama: -
tipo: funcionalidad
epica: datos
area: fullstack
prioridad: 3
fuente: ALCANCE.md G10, el tramo siguiente de la ficha 161
archivos: backend/replays/analytics/faltantes.py, backend/replays/views.py, backend/tests/test_rondas_que_faltan.py, frontend/src/rondasQueFaltan.js, frontend/src/rondasQueFaltan.test.js, frontend/src/components/RondasQueFaltan.jsx, frontend/src/pages/MatchDetail.jsx, frontend/src/pages/Datos.jsx, frontend/e2e/rondas-que-faltan.spec.js, docs/metricas.md
turnos: po 20261224T0129Z-r6it40, arquitecto 20261224T0212Z-r6it44

## PR

## Que gana quien usa la app

Al abrir una partida a la que le falta algun `.rec`, una linea arriba de las rondas dice cuales faltan y en que numeros no entra. Hoy las pestañas pasan de R2 a
R4 sin explicacion, y la lista que lo cuenta esta en otra pagina.

## Criterios de aceptacion

- [ ] `/api/matches/<id>/` trae que rondas faltan, con los mismos campos y la misma regla que `/api/import/missing-rounds/`. Test que compara las dos rutas para una
      partida con hueco, una sin el principio, una sin final y una completa.
- [ ] El detalle muestra «Falta R3», «Faltan las 2 primeras» o «Puede faltar el final, o alguien abandonó», con el texto de `rondasQueFaltan.js`, y en que
      calculos no entra. e2e.
- [ ] En una partida completa no aparece nada. e2e.
- [ ] La linea enlaza al panel «Rondas que faltan» de Datos, que explica como releer la carpeta. e2e.
- [ ] La regla vive en un solo lugar: no se copia en `views.py` ni en el frontend.

## Fuera de alcance

- Una pestaña vacia por cada ronda que falta.
- Releer la partida desde el detalle (idea G11).
- Cambiar que partidas entran en cada calculo.

## Notas del PO

- `analytics/faltantes.py` ya tiene la regla por partida (`huecos`, `faltan_al_principio`, `puede_faltar_el_final`), pero el armado de la fila esta dentro de
  `partidas_con_rondas_que_faltan`: falta separarlo para una sola partida.
- Con `seed_demo` las 29 partidas son Ranked 4-3: todas van a mostrar la sospecha del final. Ojo con los e2e del detalle que afirman lo que hay arriba de las rondas.
- La partida ya muestra `warnings` arriba (`MatchDetail.jsx`): que las dos cosas no se lean como una sola alarma, porque una rendicion no es un error.
- Implementar despues de #173 y #177, que tocan `MatchDetail.jsx`.

## Diseno

(arquitecto 20261224T0212Z-r6it44, sobre dev cf3ce3e8) Implementar despues de #173, #175 y #177: la 173 y la 177 tocan `MatchDetail.jsx`, y la 175, la nota del final de `RondasQueFaltan.jsx`. Filtros duros: pasa
(sin migracion, red ni numeros nuevos). Una forma obvia.

**La regla, en un solo lugar** (`faltantes.py`). De `partidas_con_rondas_que_faltan` salen dos funciones, sin cambiar lo que devuelve (sus tests pasan sin tocarlos):
- `que_falta(match, marcadores: dict[int, list]) -> dict`: `rounds`, `missing_start`, `missing_middle` y `maybe_end`; `marcadores` es numero de ronda -> `score_before`.
- `le_falta(faltan) -> bool`: la condicion que hoy decide si la partida entra en la lista.

**`match_detail`** suma `match.missing`: el dict de `que_falta`, o `null` si `le_falta` da falso. Los marcadores salen de `rounds`, que la vista ya armo: ninguna consulta mas. Es por partida y no
mira `excluded`.

**Frontend.**
- `rondasQueFaltan.js`: `dondeNoEntra(falta)`: «No entra en Remontadas y derrumbes» y, con `maybe_end`, «No entra en Remontadas y derrumbes ni en Partidas ganadas».
- `MatchDetail.jsx`: primer hijo del panel `#rondas`, antes de `<BarraRecorrido>`, un `<p className="note">`: «Falta R3. No entra en Remontadas y derrumbes. [Ver rondas que faltan]». El texto es
  `textoFaltantes(match.missing)`. Va ahi, al lado de las pestañas que saltan de R2 a R4, y en gris: el recuadro rojo de arriba es de `warnings`, y una rendicion no es un error. Con
  `match.excluded` se omite «No entra en…» (la cabecera ya dice que no cuenta en nada). Sin rondas no sale: ese panel ya dice «Esta partida no tiene rondas importadas.»
- El enlace va a `/datos#rondas-que-faltan`. React Router no baja a un ancla por su cuenta: `RondasQueFaltan.jsx` lo hace con el efecto de `Glosario.jsx` (`useLocation`, `hash` y `key`),
  `scrollIntoView({ block: 'start' })` cuando el hash es el suyo **y** ya hay `data` o `error`. Arriba del panel hay tablas que crecen al llegar `/import/status/`: `Datos.jsx` le pasa `listo`
  (`Boolean(status.data || status.error)`) y el efecto tambien lo espera; si no, el panel queda corrido. Baja una vez por navegacion: guardar etiquetas recarga y no tiene que volver a moverla.

**Tests (testing-strategy: la regla en Django, los textos en vitest, la pantalla en e2e).** `test_rondas_que_faltan.py`, clase `DetalleTests`:
- `test_el_detalle_dice_lo_mismo_que_la_lista`: `subTest` con hueco, sin principio, sin final y sin ninguna ronda; `match.missing` es igual a esos cuatro campos de la fila de `/api/import/missing-rounds/`.
- `test_una_completa_da_null`; `test_una_excluida_tambien_lo_dice`; `test_no_suma_consultas`: las mismas en una partida completa y en una con hueco.
- vitest: `dondeNoEntra` con y sin `maybe_end`.
- e2e, consola limpia. Con `seed_demo` (todas 4-3): el detalle dice «Puede faltar el final, o alguien abandonó» y «ni en Partidas ganadas»; el enlace lleva a Datos con el titulo del panel dentro de la
  pantalla (`toBeInViewport`). Con la ruta del detalle interceptada (`route.fetch` y cambiar `match.missing`): «Falta R3» sin nombrar Partidas ganadas; `null`, ninguna linea; excluida, sin
  «No entra en».

**`docs/metricas.md`**: la fila **Rondas que faltan** suma que el detalle de la partida lo dice con la misma regla (`match.missing`).

**Orden:** separar la regla con los tests de hoy en verde -> tests nuevos en rojo -> vista -> vitest -> componente y ancla -> e2e -> `metricas.md`.

**Puede romperse:** todas las partidas de `seed_demo` van a mostrar la linea, asi que cambia el primer `p.note` de `#rondas` en los e2e del detalle (`humo.spec.js`). Se acota el selector, no se saca
la linea.

**Verificacion manual:** abrir una partida de la lista de Datos y otra que no este en ella.

Skills: no aplica. Skills del repo: testing-strategy (arriba). OMC: plan=— (chica y de una forma obvia) · revisión=— · verificación=—

## Implementacion

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

(nada)
