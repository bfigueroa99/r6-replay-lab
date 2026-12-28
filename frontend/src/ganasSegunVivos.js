/**
 * Panel "Cuánto ganas según los vivos" de Duelos (ficha 181): lo que devuelve
 * `/api/duels/by-alive/`, como tablas de tus vivos por vivos rivales.
 */

import { MUESTRA_CORTE } from './muestra.js'
import { ETIQUETAS_LADO } from './ventajaTirada.js'

/** Del maximo presente a 1, con los que faltan: un hueco en el eje se leeria mal. */
function hasta1(valores) {
  const maximo = Math.max(0, ...valores)
  return Array.from({ length: maximo }, (_, i) => maximo - i)
}

export function ejes(states) {
  return {
    tuyos: hasta1((states || []).map((e) => e.allies)),
    rivales: hasta1((states || []).map((e) => e.enemies)),
  }
}

/** Una fila por cada cantidad de vivos tuyos; `dato` es `null` si ninguna ronda paso por ahi. */
export function tabla(states, { tuyos, rivales }) {
  const porEstado = new Map((states || []).map((e) => [`${e.allies}v${e.enemies}`, e]))
  return tuyos.map((mios) => ({
    tuyos: mios,
    celdas: rivales.map((suyos) => {
      const e = porEstado.get(`${mios}v${suyos}`)
      return {
        rivales: suyos,
        dato: e ? { rounds: e.rounds, winrate: e.winrate, poca: e.rounds < MUESTRA_CORTE } : null,
      }
    }),
  }))
}

/** Total y los lados que vienen, todas con los ejes del total: asi se comparan celda a celda. */
export function tablas(data) {
  if (!data?.states?.length) return []
  const comunes = ejes(data.states)
  return [
    { titulo: 'Total', states: data.states },
    ...data.sides.map((lado) => ({ titulo: ETIQUETAS_LADO[lado.side] || lado.side, states: lado.states })),
  ].map(({ titulo, states }) => ({ titulo, columnas: comunes.rivales, filas: tabla(states, comunes) }))
}

/** Si alguna celda de alguna tabla lleva `*`. */
export function hayPocaMuestra(lista) {
  return lista.some((t) => t.filas.some((f) => f.celdas.some((c) => c.dato?.poca)))
}
