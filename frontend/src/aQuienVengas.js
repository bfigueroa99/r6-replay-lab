/**
 * Panel "A cuántos vengas" de Compañeros: `avenge_chances` de `/api/teammates/`.
 */

import { ETIQUETAS_LADO } from './perdidasVivo.js'

const ETIQUETAS = { ...ETIQUETAS_LADO, total: 'Total' }

/** Una fila por lado con oportunidades y el total al final; `orden` fija el de la API. */
export function filasAQuienVengas(data) {
  return (data?.rows || []).map((fila, orden) => ({
    ...fila,
    etiqueta: ETIQUETAS[fila.side] ?? fila.side,
    orden,
  }))
}

/** Si alguna fila lleva `*`. */
export function hayPocas(filas) {
  return filas.some((fila) => fila.low)
}
