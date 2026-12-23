/**
 * Panel "Quién sigue vivo en las perdidas" de Compañeros: `alive_in_losses` de
 * `/api/teammates/`.
 */

/** Companeros habituales con perdidas juntos, en el orden de la API. */
export function filasVivoEnPerdidas(data) {
  return (data?.mates || []).map((f, orden) => ({
    clave: f.player_id,
    playerId: f.player_id,
    nombre: f.username,
    lost_rounds: f.lost_rounds,
    alive_at_end: f.alive_at_end,
    pct: f.pct,
    me_pct: f.me_pct,
    low_sample: f.low_sample,
    orden,
  }))
}

/** Tu numero sobre todas tus perdidas, o `null` si no hay ninguna. */
export function textoTuyo(me) {
  if (!me?.lost_rounds) return null
  const n = me.lost_rounds
  const rondas = n === 1 ? '1 ronda perdida' : `tus ${n} rondas perdidas`
  // toFixed(0), como `pct` de ui.jsx: la nota y la tabla redondean igual
  return `Terminaste vivo en ${me.alive_at_end} de ${rondas} (${me.pct.toFixed(0)}%).`
}
