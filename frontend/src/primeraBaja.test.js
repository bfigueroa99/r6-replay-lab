import { describe, expect, it } from 'vitest'

import { filasPrimeraBaja, hayPocas, textoAparte } from './primeraBaja.js'

const fila = (extra = {}) => ({ slug: 'bank', map_id: 5, side: 'Attack', team_low: false, rival_low: false, ...extra })

describe('filasPrimeraBaja', () => {
  it('sin datos no hay filas', () => {
    expect(filasPrimeraBaja(undefined)).toEqual([])
    expect(filasPrimeraBaja([])).toEqual([])
  })

  it('conserva el orden de la API y separa lado y version del mapa', () => {
    const filas = filasPrimeraBaja([fila({ side: 'Defense' }), fila(), fila({ map_id: 6 })])
    expect(filas.map((f) => [f.orden, f.side, f.map_id])).toEqual([[0, 'Defense', 5], [1, 'Attack', 5], [2, 'Attack', 6]])
    expect(new Set(filas.map((f) => f.clave)).size).toBe(3)
  })

  it('las filas por lado, que no traen mapa, tambien llevan clave propia', () => {
    const claves = filasPrimeraBaja([{ side: 'Attack' }, { side: 'Defense' }]).map((f) => f.clave)
    expect(new Set(claves).size).toBe(2)
  })
})

describe('hayPocas', () => {
  it('alcanza con que un solo grupo sea chico', () => {
    expect(hayPocas([fila(), fila({ team_low: true })])).toBe(true)
    expect(hayPocas([fila({ rival_low: true })])).toBe(true)
  })

  it('con todos los grupos grandes, o sin filas, no avisa', () => {
    expect(hayPocas([fila()])).toBe(false)
    expect(hayPocas([])).toBe(false)
    expect(hayPocas(undefined)).toBe(false)
  })
})

describe('textoAparte', () => {
  it('no dice nada si todo entro en la tabla', () => {
    expect(textoAparte({ no_winner: 0, no_kills: 0, other: 0 })).toBe('')
    expect(textoAparte(undefined)).toBe('')
  })

  it('nombra los tres motivos', () => {
    expect(textoAparte({ no_kills: 3, other: 2, no_winner: 1 })).toBe(
      'Fuera de la tabla: 3 rondas sin bajas, 2 que abrió un teamkill o una muerte sin autor conocido y 1 sin ganador.',
    )
  })

  it('nombra solo los que hay, con singular', () => {
    expect(textoAparte({ no_kills: 1, other: 0, no_winner: 0 })).toBe('Fuera de la tabla: 1 ronda sin bajas.')
    expect(textoAparte({ no_kills: 0, other: 1, no_winner: 4 })).toBe(
      'Fuera de la tabla: 1 ronda que abrió un teamkill o una muerte sin autor conocido y 4 sin ganador.',
    )
  })
})
