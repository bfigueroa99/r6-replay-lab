/**
 * Celdas de "Mueres solo" en la tabla de Operadores (ficha 142). Separado de la
 * pagina para probar la logica sin montarla.
 */

/** "75% (de 4)": la tasa lleva su n de muertes, que la tabla no muestra en otra columna. */
export function celdaMueresSolo(row) {
  const tasa = row?.untraded_death_pct
  if (tasa === null || tasa === undefined) return '—'
  return `${Math.round(tasa)}% (de ${row.deaths})`
}

/**
 * Color del chip "vs. resto". Va al reves que el winrate: morir solo menos que
 * con tus otros operadores es lo bueno. Se redondea antes, como `DeltaLado`,
 * para que un -0.4 que se ve 0 no salga verde.
 */
export function claseContraResto(delta) {
  if (delta === null || delta === undefined) return ''
  const puntos = Math.round(delta) || 0
  return puntos < 0 ? 'chip win' : puntos > 0 ? 'chip loss' : 'chip'
}
