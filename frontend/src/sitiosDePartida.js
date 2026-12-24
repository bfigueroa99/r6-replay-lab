/**
 * Panel "Sitios de esta partida" del detalle (ficha 173). Sin React: recibe
 * `sites` de /api/matches/<id>/ y devuelve filas y texto.
 */

/** Filas con su clave (un sitio puede salir en los dos lados) y el orden en que se jugaron. */
export function filasSitios(sites) {
  return (sites?.rows ?? []).map((fila, orden) => ({
    ...fila,
    clave: `${fila.site}|${fila.side}`,
    orden,
    historial: textoHistorial(fila.history),
  }))
}

/** "53% de 40": el porcentaje solo, sin cuantas rondas, no se puede juzgar. */
export function textoHistorial(history) {
  if (!history?.rounds) return '—'
  return `${history.winrate.toFixed(0)}% de ${history.rounds}${history.low_sample ? '*' : ''}`
}

/** Si hay que explicar el `*`. La fila sin historial tambien trae `low_sample`, pero sale con raya. */
export const hayPocas = (filas) => filas.some((f) => f.history.rounds > 0 && f.history.low_sample)

export const haySinHistorial = (filas) => filas.some((f) => !f.history.rounds)
