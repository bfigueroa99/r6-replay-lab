# 190. Filtrar todo por temporada

estado: propuesto
candado: -
rama: -
tipo: funcionalidad
epica: temporada-y-modo
area: fullstack
prioridad: 2
fuente: ALCANCE.md A15, tramo 2 de la ficha 180 (su «Fuera de alcance»)
archivos: -
turnos: po 20261226T0931Z-cY3Cdu6

## PR

## Que gana quien usa la app

Elegir una temporada (Y11S3, Y10S4…) en la barra de filtros y ver mapas, operadores, rivales y tendencias solo de ella, como ya se hace con el modo de juego. Hoy
hay que acordarse de las fechas de la temporada y ponerlas a mano, y aun asi una partida del día del cambio cae del lado equivocado.

## Criterios de aceptacion

- [ ] Un parametro `season` en los filtros globales (`_filters` de `views.py` y `base_queryset`) deja solo las partidas cuya `game_version` es de esa temporada, con la
      misma regla que `temporada_de` de la ficha 180: `Y11S3`, `Y11S3_Test` y `Y11S3.1` entran en `Y11S3`, y `Y11S30` no. Test.
- [ ] Una temporada que no existe o mal escrita (`season=foo`) no da 500: devuelve lo mismo que sin filtro o vacio, como los otros filtros con un valor raro. Test.
- [ ] `/api/filters/` trae la lista de temporadas que hay en tu base, de la mas nueva a la mas vieja por año y temporada (no por texto); «Sin temporada» no es una
      opcion. Test.
- [ ] Selector «Temporada» en la barra de filtros, que se ve solo si hay mas de una temporada (como el de modo), y que va en la URL (`filtrosUrl.js`). vitest y e2e.
- [ ] Las partidas excluidas siguen fuera con el filtro puesto (`test_excluir_partida.py`). Test.
- [ ] Con el filtro puesto, el panel «Por temporada» de Tendencias muestra una sola fila sin la nota de «cuando tengas partidas de otra temporada» (ya lo hace
      `notaDeTemporadas` con filtros). e2e.

## Fuera de alcance

- Comparar dos temporadas lado a lado (idea A16).
- Nombres comerciales de la temporada y fechas de inicio: serian un catalogo a mano.
- Filtrar «Sin temporada»: con versiones que el parser no reconoce es mejor arreglar el catalogo (P9).

## Notas del PO

- Implementar despues de #180 (ya en dev, PR #196): reusa `temporada_de` y su expresion.
- El molde es el filtro de modo (ficha 100, A7): parametro en `_filters`, opciones en `/api/filters/`, `mostrarSelectorDeModo` y `filtrosUrl.js`.
- `seed_demo` no trae `game_version`: el e2e tendra que interceptar `/api/filters/` o sembrar versiones sin mover los numeros de otros specs.

## Diseno

## Implementacion

## Revision

## QA

## Para el humano

(nada)
