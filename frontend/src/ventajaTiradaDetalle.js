/**
 * Ventaja tirada marcada en el detalle de partida (ficha 140): la regla de
 * Duelos (`thrown_advantage`) sobre `max_advantage` de cada ronda.
 */

/** Perdida despues de quedar con uno o mas vivos de ventaja; sin ganador no cuenta. */
export function esVentajaTirada(ronda) {
  return ronda?.my_team_won === false && (ronda?.max_advantage ?? 0) >= 1
}

/** "ventaja tirada: +N" para el `title` de la pestaña (va despues de " · "), o vacio. */
export function textoVentajaTirada(ronda) {
  return esVentajaTirada(ronda) ? `ventaja tirada: +${ronda.max_advantage}` : ''
}
