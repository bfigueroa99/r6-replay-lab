# 179. El detalle de la partida dice que rondas le faltan

estado: propuesto
candado: arquitecto 2026-12-24 02:13
rama: -
tipo: funcionalidad
epica: datos
area: fullstack
prioridad: 3
fuente: ALCANCE.md G10, el tramo siguiente de la ficha 161
archivos: -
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

## Implementacion

## Revision

## QA

## Verificar en el PC

## Pendiente

## Para el humano

(nada)
