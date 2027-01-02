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

/**
 * "53% de 40": el porcentaje solo, sin cuantas rondas, no se puede juzgar. Las
 * sin ganador no entran al porcentaje y van aparte: "50% de 6 · 10 sin ganador".
 * El `*` mira todas las jugadas, por eso cierra el texto.
 */
export function textoHistorial(history) {
  if (!history?.rounds) return '—'
  const conGanador = history.rounds_decided
  const aparte = `${history.rounds - conGanador} sin ganador`
  // hay historial, pero no winrate
  if (history.winrate === null) return aparte
  const resto = history.rounds > conGanador ? ` · ${aparte}` : ''
  return `${history.winrate.toFixed(0)}% de ${conGanador}${resto}${history.low_sample ? '*' : ''}`
}

/** Si hay que explicar el `*`. Una fila sin winrate tambien trae `low_sample`, pero sale sin porcentaje. */
export const hayPocas = (filas) => filas.some((f) => f.history.winrate !== null && f.history.low_sample)

export const haySinHistorial = (filas) => filas.some((f) => !f.history.rounds)
