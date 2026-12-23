import { describe, expect, it } from 'vitest'

import { filasMapaYSitio, hayMuestraChica } from './mapaYSitio.js'

const fila = (side, extra = {}) => ({
  slug: 'bank',
  map_id: 5,
  map: 'Bank',
  site: '2F CEO Office',
  side,
  rounds: 20,
  low_sample: false,
  ...extra,
})

describe('filasMapaYSitio', () => {
  it('sin datos no hay filas', () => {
    expect(filasMapaYSitio(undefined)).toEqual([])
    expect(filasMapaYSitio({ min_rounds: 15, rows: [] })).toEqual([])
  })

  it('los dos lados de un sitio y dos versiones del mapa llevan claves distintas', () => {
    const filas = filasMapaYSitio({ rows: [fila('Attack'), fila('Defense'), fila('Attack', { map_id: 6 })] })
    expect(new Set(filas.map((f) => f.clave)).size).toBe(3)
  })

  it('conserva el orden de la API', () => {
    const filas = filasMapaYSitio({ rows: [fila('Defense'), fila('Attack')] })
    expect(filas.map((f) => f.side)).toEqual(['Defense', 'Attack'])
  })
})

describe('hayMuestraChica', () => {
  it('avisa si alguna fila viene marcada', () => {
    expect(hayMuestraChica([fila('Attack'), fila('Defense', { low_sample: true })])).toBe(true)
    expect(hayMuestraChica([fila('Attack')])).toBe(false)
    expect(hayMuestraChica([])).toBe(false)
  })
})
