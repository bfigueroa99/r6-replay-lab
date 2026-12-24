# 183. Volver a ver los 1vX que se te escaparon

estado: propuesto
candado: arquitecto 2026-12-24 22:20 UTC
rama: -
tipo: funcionalidad
epica: rivales
area: fullstack
prioridad: 3
fuente: ALCANCE.md D23, dejada en el Fuera de alcance de la 172
archivos: -
turnos: po 20261224T0252Z-r6it48

## PR

## Que gana quien usa la app

La 172 dice cuantas veces un rival quedo solo y gano igual, pero no lleva a ninguna de esas rondas. Con un tipo mas en el buscador de Rondas se abren una por una: son las
rondas casi ganadas, las mas utiles de revisar con el equipo.

## Criterios de aceptacion

Implementar despues de #172 (el numero sale de su panel).

- [ ] En Rondas, un tipo mas: «Un rival te ganó el 1vX». Trae las rondas tuyas perdidas en que un jugador del otro equipo quedo como unico vivo del suyo contra al menos uno de los tuyos. Test con
      una que perdieron, una que ganaron y una sin ganador: solo sale la primera.
- [ ] El equipo se compara fila a fila en esa ronda, como en la 172: un clutch de un compañero no cuenta como rival. Test con tu fila en el equipo 0 y en el 1.
- [ ] Con los mismos filtros, el total del buscador es el «Se te escaparon» del Total del panel de Duelos. Test que compara los dos.
- [ ] El panel de Duelos enlaza a esas rondas con los filtros de la barra; sin ninguna escapada no hay enlace. e2e.
- [ ] Una partida excluida no entra, y buscar por este tipo no agrega consultas por fila. Test.
- [ ] El tipo funciona con lo que ya hace el buscador: recorrer las rondas encontradas (168) y bajar el CSV de todas (170).

## Fuera de alcance

- Los 1vX rivales que tu equipo si cerro.
- Filtrar por un rival o por un tramo (1v1, 1v2, 1v3+).
- Buscar por dos condiciones a la vez (idea F33).

## Notas del PO

- Verificado en dev f1d7104c: `TIPOS_DE_RONDA` (`aggregates.py`) son `Q` sobre tu fila; este tipo mira filas de otros en la misma ronda, asi que necesita un `Exists`. Decidir si el diccionario
  admite las dos formas o si el caso va aparte.
- En una ronda hay a lo mas un ultimo vivo del otro equipo: contar rondas y contar intentos da lo mismo.

## Diseno

## Implementacion

## Revision

## QA

## Pendiente

## Para el humano

(nada)
