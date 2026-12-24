import { describe, expect, it } from 'vitest'

import { filasAQuienVengas, hayPocas } from './aQuienVengas.js'

const fila = (side, low) => ({
  side,
  chances: low ? 12 : 40,
  by_me: 4,
  by_other: 2,
  nobody: 6,
  by_me_pct: 33.3,
  nobody_pct: 50,
  low,
})

describe('filasAQuienVengas', () => {
  it('sin datos devuelve lista vacia', () => {
    expect(filasAQuienVengas(undefined)).toEqual([])
    expect(filasAQuienVengas({ min_chances: 30, rows: [] })).toEqual([])
  })

  it('nombra cada lado y fija el orden de la API', () => {
    const filas = filasAQuienVengas({ rows: [fila('Attack', true), fila('Defense', false), fila('total', false)] })
    expect(filas.map((f) => [f.orden, f.etiqueta])).toEqual([
      [0, 'Ataque'],
      [1, 'Defensa'],
      [2, 'Total'],
    ])
  })

  it('conserva los conteos y las tasas', () => {
    expect(filasAQuienVengas({ rows: [fila('Attack', true)] })[0]).toMatchObject(fila('Attack', true))
  })
})

describe('hayPocas', () => {
  it('avisa si alguna fila no llega al minimo', () => {
    expect(hayPocas([fila('Attack', true), fila('total', false)])).toBe(true)
    expect(hayPocas([fila('total', false)])).toBe(false)
    expect(hayPocas([])).toBe(false)
  })
})
