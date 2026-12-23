/**
 * Panel "Que mapas te tocan" de Tendencias: partidas por mapa y semana.
 * Los conteos y el winrate salen de `/api/maps/weekly/`.
 */

import { MUESTRA_PARTIDAS } from './margen.js'
import { fechaCorta } from './ultimaVez.js'

const DIA_MS = 24 * 60 * 60 * 1000

/** Una columna por semana, de la mas vieja a la mas nueva; `s0`, `s1`... son las claves de cada fila. */
export function columnasDeSemana(weeks) {
  return (weeks || []).map(({ start, matches }, i) => {
    const lunes = fechaCorta(start)
    return {
      key: `s${i}`,
      label: lunes.slice(0, 5),
      help: `Semana del lunes ${lunes}: ${matches} ${matches === 1 ? 'partida' : 'partidas'}`,
    }
  })
}

export function filasMapasPorSemana(data) {
  return (data?.maps || []).map((mapa) => ({
    ...mapa,
    ...Object.fromEntries(mapa.weeks.map((partidas, i) => [`s${i}`, partidas])),
    clave: `${mapa.slug}-${mapa.map_id}`,
    poca: mapa.decided > 0 && mapa.decided < MUESTRA_PARTIDAS,
  }))
}

/** Hay semanas sin partidas entre medio, que no tienen columna. */
export function hayHuecos(weeks) {
  // `Date.parse` de una fecha sola es UTC: en hora local, el cambio de horario
  // da semanas de 6,96 o 7,04 dias
  const dias = (weeks || []).map(({ start }) => Date.parse(start) / DIA_MS)
  return dias.some((dia, i) => i > 0 && dia - dias[i - 1] > 7)
}
