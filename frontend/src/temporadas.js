/** Tabla "Por temporada" de Tendencias (ficha 180). */

/**
 * Filas de `by_season` con su etiqueta. `orden` es la posicion que trae la API:
 * `DataTable` siempre ordena, y como texto `Y9S4` queda despues de `Y10S1`.
 */
export function filasPorTemporada(bySeason) {
  return (bySeason ?? []).map((fila, orden) => ({ ...fila, temporada: fila.season || 'Sin temporada', orden }))
}

/** Con una sola fila no hay que comparar. Con filtros las otras temporadas pueden existir y no verse. */
export function notaDeTemporadas(filas, conFiltros = false) {
  if (filas.length !== 1) return ''
  if (!filas[0].season) return 'Estas partidas no dicen de qué temporada son.'
  return conFiltros ? '' : 'Cuando tengas partidas de otra temporada, acá se comparan.'
}
