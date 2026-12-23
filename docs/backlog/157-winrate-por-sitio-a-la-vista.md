# 157. Winrate por mapa y sitio, por lado, a la vista

estado: propuesto
candado: arquitecto 2026-12-23T17:12Z
rama: -
tipo: funcionalidad
epica: paridad-referencia
area: fullstack
prioridad: 2
fuente: ALCANCE.md R7 (Investigador 20261221T2046Z-crmpqE6, aurelix.app/features); `aggregates.by_site` ya existe y solo lo usan el Coach y el CSV desde que se retiro la pagina de mapas (096fd52)
archivos: -
turnos: po 20261222T1331Z-ci46UgC, arquitecto 20261223T1646Z-r6it01

## PR

## Que gana quien usa la app

Ver en una tabla, por mapa (con su version) y sitio, cuantas rondas jugaste, cuantas ganaste y tu winrate, separado en ataque y defensa: saber en que sitio de que mapa pierdes mas, que es lo primero que muestra la referencia. Hoy ese numero lo calcula la app pero no lo muestra ninguna pagina.

## Criterios de aceptacion

- [ ] Un panel «Por mapa y sitio» en Tendencias (decision reversible del PO: ver `## Para el humano`) con una fila por mapa (etiqueta de version como el resto de las pantallas, ficha 74), sitio y lado: rondas, ganadas, perdidas y winrate; ordenable como las demas tablas (`DataTable`).
- [ ] El numero sale de `by_site` (o de una variante que agrega el lado, `round__my_side`), calculado sobre las filas ya importadas, sin columnas nuevas ni migracion; respeta los filtros globales (fecha, mapa, tipo de partida, lado, operador, excluidas) igual que el CSV `sitios`. Test de backend con un fixture de dos sitios y dos lados que fije rondas, ganadas y winrate de cada fila.
- [ ] Las rondas sin sitio (`site` vacio) no aparecen, y una ronda sin ganador cuenta como dice `docs/metricas.md` para el winrate de ronda; si la regla existente es otra, se usa la existente y se anota.
- [ ] Muestra minima: las filas con menos rondas que la minima de mapa de `metricas.md` se ven atenuadas o se esconden con el mismo criterio que ya usa la app para mapas; estado vacio con el texto de `textoSinFilas`.
- [ ] Fila en `docs/metricas.md` si el winrate por sitio y lado no la tiene todavia; e2e que abra Tendencias con `seed_demo` y vea al menos una fila con su sitio y su lado.

## Fuera de alcance

- Mostrar el winrate historico del sitio en el detalle de partida (idea R8 de `ALCANCE.md`).
- Cambiar el panel «Por sitio» de Operadores (operador contra el resto en ese sitio, ficha 93) o las señales del Coach que usan `by_site`.
- Mapas de calor o posiciones: el `.rec` no las trae.

## Diseno

## Implementacion

## Para el humano

- Donde vive la tabla: el PO eligio Tendencias (ya junta cortes del historial: por dia, por partida, por marcador). Alternativas: Operadores (junto a «Por sitio», que es por operador) o una tabla en el Resumen. Es reversible: si prefieres otra pagina, escribelo en `## Para el equipo` y el Arquitecto la mueve.
