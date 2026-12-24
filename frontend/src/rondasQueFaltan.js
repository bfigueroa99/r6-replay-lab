/** Textos del panel "Rondas que faltan" de Datos (`/api/import/missing-rounds/`). */

const enLista = (partes) =>
  partes.length > 1 ? `${partes.slice(0, -1).join(', ')} y ${partes.at(-1)}` : partes[0]

/** Que le falta a una partida, en el orden en que se jugo. */
export function textoFaltantes({ rounds, missing_start: principio, missing_middle: medio, maybe_end: final }) {
  if (!rounds) return 'No quedó ninguna ronda'
  const partes = []
  if (principio) partes.push(principio === 1 ? 'Falta la primera' : `Faltan las ${principio} primeras`)
  if (medio.length) partes.push(`${medio.length === 1 ? 'Falta' : 'Faltan'} ${enLista(medio)}`)
  if (final) partes.push('Puede faltar el final, o alguien abandonó')
  return partes.join(' · ')
}

export function resumenFaltantes(filas) {
  return `${filas.length} partida${filas.length === 1 ? '' : 's'}`
}
