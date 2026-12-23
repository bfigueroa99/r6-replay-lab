/**
 * Quien cierra la ronda (panel de Duelos, ficha 143): en las rondas que
 * terminan por eliminacion, si la ultima baja fue tuya cuando ganan y si
 * caiste ultimo cuando pierden. Los numeros salen de `/api/duels/closing/`.
 */

import { MUESTRA_CORTE } from './muestra.js'

const ETIQUETAS = { Attack: 'Ataque', Defense: 'Defensa', total: 'Total' }

/** Alguna fila con rondas ganadas o perdidas que cuentan; si no, va una nota. */
export function hayCierres(data) {
  return (data?.sides || []).some((fila) => fila.won_rounds > 0 || fila.lost_rounds > 0)
}

const poca = (n, minimo) => n > 0 && n < minimo

/**
 * Las filas en el orden de la API (`orden` lo fija para la tabla). `poca`
 * marca una mitad (ganadas o perdidas) con rondas pero bajo el corte comun.
 */
export function filasDeCierre(data, minimo = MUESTRA_CORTE) {
  return (data?.sides || []).map((fila, orden) => ({
    ...fila,
    orden,
    label: ETIQUETAS[fila.side] || fila.side,
    poca: poca(fila.won_rounds, minimo) || poca(fila.lost_rounds, minimo),
  }))
}

/** "12 de 30 (40%)": el conteo, sobre cuantas rondas y el porcentaje; raya sin rondas. */
export function textoCelda(conteo, n, porcentaje) {
  if (!n || porcentaje === null || porcentaje === undefined) return '—'
  // el mismo redondeo que `pct` de ui.jsx, sin atar la logica a los componentes
  return `${conteo} de ${n} (${Number(porcentaje).toFixed(0)}%)`
}
