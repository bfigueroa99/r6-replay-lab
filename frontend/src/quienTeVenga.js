/**
 * Panel "Quién te venga" de Compañeros (ficha 109): las filas de `synergy` de
 * `/api/teammates/` con `avenged` y `alive_not_avenged`.
 */

/** Solo quien alguna vez estaba vivo cuando caiste; la tasa mas alta arriba. */
export function filasQuienTeVenga(synergy) {
  return (synergy || [])
    .filter((f) => f.avenged + f.alive_not_avenged > 0)
    .sort(
      // con al menos una muerte contada la tasa nunca es nula; el nombre desempata
      (a, b) => (b.avenge_rate ?? -1) - (a.avenge_rate ?? -1) || a.username.localeCompare(b.username),
    )
}
