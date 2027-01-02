/**
 * El «N de M» de las rondas ganadas (ficha 191), en el Inicio y en el detalle.
 */

/**
 * "87 de 164 · 39 sin ganador". M es el denominador del winrate: con todas las
 * rondas ahi, el porcentaje de al lado no cerraria con sus propios numeros.
 */
export function textoRondas({ rounds, rounds_decided: conGanador, rounds_won: ganadas }) {
  const sinGanador = rounds - conGanador
  const aparte = `${sinGanador} sin ganador`
  if (sinGanador > 0 && !conGanador) return aparte
  return `${ganadas} de ${conGanador}${sinGanador > 0 ? ` · ${aparte}` : ''}`
}

/**
 * Lo que sigue a "ganas el 54%" cuando la frase ya dijo cuantas rondas son:
 * nada si todas tienen ganador, y si no, de cuantas sale el porcentaje.
 */
export function deLasConGanador({ rounds, rounds_decided: conGanador } = {}) {
  return conGanador && conGanador < rounds ? ` de las ${conGanador} con ganador` : ''
}
