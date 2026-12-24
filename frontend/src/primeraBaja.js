/**
 * Panel "Qué hace tu equipo con la primera baja" de Tendencias. Los numeros y
 * la marca de muestra chica salen de `/api/rounds/first-kill/`.
 */

/** Las filas de la API con su orden y una clave por version de mapa y lado. */
export function filasPrimeraBaja(filas) {
  return (filas || []).map((fila, orden) => ({
    ...fila,
    orden,
    clave: `${fila.slug ?? ''}-${fila.map_id ?? ''}-${fila.side}`,
  }))
}

export function hayPocas(filas) {
  return (filas || []).some((fila) => fila.team_low || fila.rival_low)
}

const MOTIVOS = [
  ['no_kills', 'sin bajas'],
  ['other', 'que abrió un teamkill o una muerte sin autor conocido'],
  ['no_winner', 'sin ganador'],
]

/** Las rondas que no entran en la tabla y por que; '' si entraron todas. */
export function textoAparte(apart) {
  const partes = MOTIVOS.filter(([clave]) => apart?.[clave] > 0).map(([clave, motivo], i) => {
    const n = apart[clave]
    // el sustantivo va una sola vez, en el primer motivo que haya
    const rondas = i === 0 ? (n === 1 ? ' ronda' : ' rondas') : ''
    return `${n}${rondas} ${motivo}`
  })
  if (!partes.length) return ''
  const ultima = partes.pop()
  return `Fuera de la tabla: ${partes.length ? `${partes.join(', ')} y ` : ''}${ultima}.`
}
