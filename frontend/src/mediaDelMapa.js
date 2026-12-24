/**
 * Panel "Contra tu media en <mapa>" del detalle (ficha 165). Sin React: recibe
 * `my_totals` y `map_average` de /api/matches/<id>/ y devuelve texto.
 */

import { filaNumerica } from './compararPartidas.js'

const GUION = '—'

const CIFRAS = [
  ['winrate', 'Rondas ganadas', 0, '%', ' pts'],
  ['kst_pct', 'KST', 0, '%', ' pts'],
  ['kpr', 'KPR', 2, '', ''],
  ['rating', 'Rating', 2, '', ''],
]

const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`

/** Las cuatro cifras, o nada si la media no llega a su minimo de rondas. */
export function filasContraMedia(mios, media) {
  if (!mios?.rounds || !media || media.rounds < media.min_rounds) return []
  return CIFRAS.map(([clave, etiqueta, decimales, sufijo, unidad], orden) => {
    const formato = (v) => `${v.toFixed(decimales)}${sufijo}`
    // sin `mejor`: una partida son pocas rondas para pintarla de buena o mala
    const fila = filaNumerica(clave, etiqueta, mios[clave], media[clave], formato, decimales, unidad)
    return { clave, etiqueta, orden, esta: fila.a, media: fila.b, diferencia: fila.diferencia || GUION }
  })
}

/** De cuantas rondas sale la media, o por que no hay comparacion. */
export function notaMedia(media, mapa) {
  const { rounds, matches, min_rounds: minimo } = media
  if (!rounds) {
    // las excluidas no entran en la media: sin decirlo, "primera" podria ser falso
    return `Es tu primera partida en ${mapa}, sin contar las excluidas: todavía no hay con qué comparar.`
  }
  if (rounds < minimo) {
    return `Solo tienes ${plural(rounds, 'ronda', 'rondas')} más en ${mapa}: hacen falta ${minimo} para comparar.`
  }
  return `Tu media son ${plural(rounds, 'ronda', 'rondas')} de ${plural(matches, 'partida', 'partidas')} en ${mapa}, sin contar esta.`
}
