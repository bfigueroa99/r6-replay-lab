/** Descarga de "Tus rondas en CSV" de Datos: una fila por jugador y ronda. */

import { qs } from './api.js'
import { filtrosDeUrl, queryDeFiltros } from './filtrosUrl.js'

export function enlaceRondas(filtros) {
  return `/api/export/${qs({ table: 'round_players', ...filtros })}`
}

/** Datos no tiene barra de filtros: sin decirlo, el archivo saldria recortado a escondidas. */
export function textoFiltros(filtros) {
  const n = Object.keys(filtrosDeUrl(queryDeFiltros(filtros))).length
  if (!n) return ''
  return n === 1
    ? 'Lleva el filtro que tienes puesto en las otras páginas.'
    : `Lleva los ${n} filtros que tienes puestos en las otras páginas.`
}
