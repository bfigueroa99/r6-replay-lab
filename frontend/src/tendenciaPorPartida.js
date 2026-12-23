/**
 * Los graficos por partida del Inicio y de Tendencias (ficha 164), sin React:
 * la linea son tus ultimas partidas juntas y cada partida queda como punto.
 */

import { fmt } from './components/ui.jsx'
import { MUESTRA_CORTE } from './muestra.js'

const rondas = (n) => `${n} ronda${n === 1 ? '' : 's'}`

/** Las filas de `by_match` con su numero de orden y el titulo del tooltip. */
export function filasDeSerie(byMatch) {
  return (byMatch || []).map((row, i) => ({
    ...row,
    n: i + 1,
    label: `${row.map} · ${row.played_at.slice(5, 16).replace('T', ' ')} · ${rondas(row.rounds)}`,
  }))
}

export function conTendencia(series) {
  return series.some((fila) => fila.trend)
}

export function notaTendencia(series, ventana) {
  if (!conTendencia(series)) {
    const faltan = ventana - series.length
    return `${faltan === 1 ? 'Falta 1 partida' : `Faltan ${faltan} partidas`} para ver tu tendencia de ${ventana}.`
  }
  const juntas = series[series.length - 1].trend.rounds
  const aviso = juntas < MUESTRA_CORTE ? ', pocas rondas' : ''
  return `Línea: tus últimas ${ventana} partidas juntas (${rondas(juntas)} en la última${aviso}). Puntos: cada partida.`
}

/** `tendencia` es del grafico entero: las primeras partidas no la tienen aunque el resto si. */
export function valorTooltip(fila, { key, digitos }, tendencia) {
  const suelta = fmt(fila[key], digitos)
  return tendencia ? `${fmt(fila.trend?.[key], digitos)} (esta partida ${suelta})` : suelta
}
