/** Tests de "Cuánto ganas según los vivos" de Duelos (ficha 181). */

import { describe, expect, it } from 'vitest'

import { ejes, hayPocaMuestra, tabla, tablas } from './ganasSegunVivos.js'

const estado = (allies, enemies, rounds = 30, won = 15) => ({
  allies, enemies, rounds, won, winrate: (100 * won) / rounds,
})

describe('ejes', () => {
  it('van del maximo presente a 1, sin saltarse los que faltan', () => {
    expect(ejes([estado(4, 3), estado(1, 1)])).toEqual({ tuyos: [4, 3, 2, 1], rivales: [3, 2, 1] })
  })

  it('crecen si alguna ronda tiene mas de cinco', () => {
    expect(ejes([estado(6, 5)])).toEqual({ tuyos: [6, 5, 4, 3, 2, 1], rivales: [5, 4, 3, 2, 1] })
  })

  it('sin estados quedan vacios', () => {
    expect(ejes(undefined)).toEqual({ tuyos: [], rivales: [] })
  })
})

describe('tabla', () => {
  it('pone cada estado en su fila (tus vivos) y su columna (rivales), y null donde no hay rondas', () => {
    const states = [estado(2, 1, 40, 30), estado(1, 2, 10, 1)]
    const filas = tabla(states, ejes(states))
    expect(filas.map((f) => f.tuyos)).toEqual([2, 1])
    expect(filas[0].celdas).toEqual([
      { rivales: 2, dato: null },
      { rivales: 1, dato: { rounds: 40, winrate: 75, poca: false } },
    ])
    expect(filas[1].celdas).toEqual([
      { rivales: 2, dato: { rounds: 10, winrate: 10, poca: true } },
      { rivales: 1, dato: null },
    ])
  })

  it('29 rondas avisan y 30 no', () => {
    const states = [estado(1, 1, 29, 10)]
    expect(tabla(states, ejes(states))[0].celdas[0].dato.poca).toBe(true)
    const justas = [estado(1, 1, 30, 10)]
    expect(tabla(justas, ejes(justas))[0].celdas[0].dato.poca).toBe(false)
  })
})

describe('tablas', () => {
  const data = {
    rounds: 60,
    states: [estado(3, 3, 60, 30), estado(2, 3, 30, 10)],
    sides: [{ side: 'Defense', rounds: 60, states: [estado(3, 3, 60, 30)] }],
  }

  it('total primero y despues los lados que vienen, con los mismos ejes', () => {
    const [total, defensa, ...resto] = tablas(data)
    expect(resto).toEqual([])
    expect([total.titulo, defensa.titulo]).toEqual(['Total', 'Defensa'])
    // la fila del 2 esta aunque ese lado no paso por ahi
    expect(defensa.filas.map((f) => f.tuyos)).toEqual([3, 2, 1])
    expect(defensa.columnas).toEqual([3, 2, 1])
  })

  it('sin rondas, o sin ningun estado con los dos lados vivos, no hay tablas', () => {
    expect(tablas(null)).toEqual([])
    expect(tablas({ rounds: 0, states: [], sides: [] })).toEqual([])
    expect(tablas({ rounds: 2, states: [], sides: [{ side: 'Attack', rounds: 2, states: [] }] })).toEqual([])
  })

  it('hayPocaMuestra mira todas las tablas, no solo el total', () => {
    expect(hayPocaMuestra(tablas(data))).toBe(false)
    const conLado = { ...data, sides: [{ side: 'Attack', rounds: 5, states: [estado(3, 3, 5, 5)] }] }
    expect(hayPocaMuestra(tablas(conLado))).toBe(true)
  })
})
