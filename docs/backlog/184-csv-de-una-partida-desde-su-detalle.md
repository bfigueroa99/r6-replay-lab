# 184. Bajar una sola partida en CSV

estado: propuesto
candado: arquitecto 2026-12-24 22:20 UTC
rama: -
tipo: funcionalidad
epica: exportar
area: fullstack
prioridad: 3
fuente: ALCANCE.md H16
archivos: -
turnos: po 20261224T0252Z-r6it48

## PR

## Que gana quien usa la app

Desde el detalle de una partida, un boton baja un CSV con los diez jugadores de cada ronda de **esa** partida, para mandarselo a un coach o a un compañero. Hoy hay que ir a Datos, bajar todo el
historial y recortarlo en la planilla.

## Criterios de aceptacion

- [ ] En el detalle, «Descargar CSV de la partida» baja una fila por jugador y ronda con las mismas columnas, el mismo orden y los mismos nombres que «Descargar tus rondas (CSV)» de Datos. Test que
      compara las filas con las de esa partida en el archivo completo.
- [ ] El nombre del archivo dice el mapa y la fecha de la partida. e2e que lo baja.
- [ ] Una partida excluida de los agregados tambien se puede bajar desde su detalle (la pagina ya la muestra completa) y sigue sin entrar en el archivo de Datos. Test de las dos cosas.
- [ ] Un nick que empieza con `=`, `+`, `-` o `@` sale con el apostrofo, como en Datos. Test.
- [ ] Una partida que no existe da 404 y un id que no es numero no da 500. Una partida sin rondas no muestra el boton.

## Fuera de alcance

- El feed de bajas (idea H15) y la matriz de duelos (idea H5).
- Un .zip con los `.rec` (idea H9).

## Notas del PO

- Verificado en dev f1d7104c: `round_players` (`aggregates.py`) parte de `base_queryset`, que deja afuera las excluidas: para una sola partida hace falta otra entrada, sin duplicar las columnas. Ojo con
  `CLAUDE.md`: una excluida no cuenta en ningun agregado; esto no es un agregado, es la partida que se esta mirando.
- La 149 ya resolvio el formato para Excel en español y la descarga dentro de la app de escritorio: usar lo mismo.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
