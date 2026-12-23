/**
 * "En la apertura" de Operadores (ficha 158): en cuantas de tus rondas estuviste
 * en el primer duelo. Separado de la pagina para probar la logica sin montarla.
 */

/** La muestra minima de Operador en `docs/metricas.md`; aca no oculta, avisa. */
export const OPERADOR_MIN_RONDAS = 12

export function pocasRondas(row) {
  return row?.rounds > 0 && row.rounds < OPERADOR_MIN_RONDAS
}

/** "10% (4)": la tasa lleva su n de aperturas, que es la base de la columna "Aperturas" de al lado. */
export function celdaParticipacion(row) {
  const tasa = row?.opening_duel_rate
  if (tasa === null || tasa === undefined) return '—'
  return `${Math.round(tasa)}% (${row.opening_duels})`
}

/**
 * El total del lado. Suma los conteos de las filas: el promedio de los
 * porcentajes pesaria igual un operador de 2 rondas que uno de 98.
 */
export function textoParticipacion(rows) {
  const suma = (clave) => (rows || []).reduce((n, row) => n + (row[clave] || 0), 0)
  const rondas = suma('rounds')
  if (!rondas) return ''
  const duelos = suma('opening_duels')
  const ganados = suma('opening_kills')
  const base = `Estuviste en el primer duelo en ${duelos} de tus ${rondas} rondas (${Math.round((duelos / rondas) * 100)}%)`
  if (!duelos) return `${base}.`
  if (duelos === 1) return `${base} y lo ${ganados ? 'ganaste' : 'perdiste'}.`
  return `${base} y ganaste ${ganados} de esos ${duelos}.`
}
