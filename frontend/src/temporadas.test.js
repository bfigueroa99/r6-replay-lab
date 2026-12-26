/** Tests de la tabla por temporada de Tendencias (ficha 180). */

import { describe, expect, it } from 'vitest'

import { filasPorTemporada, notaDeTemporadas } from './temporadas.js'

const filas = (...temporadas) => filasPorTemporada(temporadas.map((season) => ({ season, matches: 1 })))

describe('filasPorTemporada', () => {
  it('conserva el orden de la API: como texto Y9S4 iria despues de Y10S1', () => {
    expect(filas('Y11S1', 'Y10S4', 'Y9S4', '')).toEqual([
      { season: 'Y11S1', matches: 1, temporada: 'Y11S1', orden: 0 },
      { season: 'Y10S4', matches: 1, temporada: 'Y10S4', orden: 1 },
      { season: 'Y9S4', matches: 1, temporada: 'Y9S4', orden: 2 },
      { season: '', matches: 1, temporada: 'Sin temporada', orden: 3 },
    ])
  })

  it('sin datos da una lista vacia', () => {
    expect(filasPorTemporada(undefined)).toEqual([])
  })
})

describe('notaDeTemporadas', () => {
  it('con una sola temporada dice que falta para comparar', () => {
    expect(notaDeTemporadas(filas('Y11S3'))).toBe('Cuando tengas partidas de otra temporada, acá se comparan.')
  })

  it('con filtros no lo dice: las otras temporadas pueden estar filtradas', () => {
    expect(notaDeTemporadas(filas('Y11S3'), true)).toBe('')
  })

  it('si ninguna dice su temporada lo aclara, con filtros o sin ellos', () => {
    const nota = 'Estas partidas no dicen de qué temporada son.'
    expect(notaDeTemporadas(filas(''))).toBe(nota)
    expect(notaDeTemporadas(filas(''), true)).toBe(nota)
  })

  it('con dos filas o ninguna no hay nota', () => {
    expect(notaDeTemporadas(filas('Y11S3', ''))).toBe('')
    expect(notaDeTemporadas([])).toBe('')
  })
})
