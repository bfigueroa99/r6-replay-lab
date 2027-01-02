/**
 * Tabla "Por lado" del panel Sinergia de Compañeros (ficha 144):
 * `synergy_by_side` de `/api/teammates/`.
 */

/** Filas con claves planas: `DataTable` ordena y exporta por clave. */
export function filasPorLadoDeCompanero(data) {
  return (data?.rows || []).map(({ player_id, username, rounds, attack, defense }) => ({
    player_id,
    username,
    rounds,
    attack_winrate: attack.winrate,
    attack_rounds: attack.rounds,
    attack_rating: attack.rating,
    attack_low: attack.low_sample,
    defense_winrate: defense.winrate,
    defense_rounds: defense.rounds,
    defense_rating: defense.rating,
    defense_low: defense.low_sample,
  }))
}

/** "58% (60)": partir por lado deja la mitad de la muestra, asi que el % no va sin su n. */
export function textoCeldaLado(winrate, rounds) {
  if (!rounds) return '—'
  // rondas sin ninguna con ganador: hay muestra, pero no winrate
  return `${winrate === null ? '—' : `${winrate.toFixed(0)}%`} (${rounds})`
}

/** Tu propio numero por lado, la vara de la tabla; '' si ninguno tiene winrate. */
export function textoTuLado(me) {
  const partes = [
    [me?.attack, 'en ataque'],
    [me?.defense, 'en defensa'],
  ]
    .filter(([lado]) => lado?.rounds && lado.winrate !== null)
    .map(([lado, donde]) => {
      const rating = lado.rating === null ? '' : ` (rating ${lado.rating.toFixed(2)})`
      return `${lado.winrate.toFixed(0)}% ${donde}${rating}`
    })
  return partes.length ? `Tú, con todos: ${partes.join(' y ')}.` : ''
}
