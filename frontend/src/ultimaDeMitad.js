/**
 * Tabla "Última ronda antes del cambio de lado" de Tendencias: `by_half_closer`
 * de `/api/trends/`.
 */

import { ETIQUETAS_LADO } from './perdidasVivo.js'

const CIERRES = { last: 'última antes del cambio', rest: 'resto' }

/** Filas en el orden de la API, o `[]` si no hay ninguna ultima que comparar. */
export function filasUltimaDeMitad(data) {
  const filas = data || []
  if (!filas.some((fila) => fila.closer === 'last' && fila.rounds > 0)) return []
  return filas.map((fila, orden) => ({
    ...fila,
    orden,
    clave: `${fila.side}-${fila.closer}`,
    // el lado va delante: "Resto" a secas ya es una fila de la tabla de al lado
    tramo: `${ETIQUETAS_LADO[fila.side]}: ${CIERRES[fila.closer]}`,
  }))
}
