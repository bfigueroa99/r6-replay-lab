import { describe, expect, it } from 'vitest'

import { filasPorTramo, filasRivales, hayPocas, notaUnSoloIntento } from './clutchRival.js'

const datos = {
  min_attempts: 5,
  total: { attempts: 9, escaped: 4, pct: 44.4, low_sample: false },
  by_vs: [
    { vs: 1, label: '1v1', attempts: 7, escaped: 4, pct: 57.1, low_sample: false },
    { vs: 3, label: '1v3+', attempts: 2, escaped: 0, pct: 0, low_sample: true },
  ],
  rivals: [
    { player_id: 8, username: 'Beta', attempts: 3, escaped: 2, pct: 66.7, low_sample: true },
    { player_id: 5, username: 'Alfa', attempts: 3, escaped: 1, pct: 33.3, low_sample: true },
  ],
  single_attempt: 3,
}

describe('filasPorTramo', () => {
  it('los tramos en el orden de la API y el total al final', () => {
    const filas = filasPorTramo(datos)
    expect(filas.map((f) => [f.clave, f.label, f.attempts, f.escaped, f.orden])).toEqual([
      ['1v1', '1v1', 7, 4, 0],
      ['1v3+', '1v3+', 2, 0, 1],
      ['total', 'Total', 9, 4, 2],
    ])
  })

  it('sin intentos o sin datos no hay filas, tampoco la del total', () => {
    expect(filasPorTramo({ total: { attempts: 0, escaped: 0, pct: null }, by_vs: [] })).toEqual([])
    expect(filasPorTramo(undefined)).toEqual([])
  })
})

describe('filasRivales', () => {
  it('conserva el orden de la API, que desempata por escapadas y nick', () => {
    expect(filasRivales(datos).map((f) => [f.username, f.orden])).toEqual([
      ['Beta', 0],
      ['Alfa', 1],
    ])
    expect(filasRivales(undefined)).toEqual([])
  })
})

describe('hayPocas', () => {
  it('si alguna fila de cualquiera de las dos tablas lleva *', () => {
    expect(hayPocas(filasPorTramo(datos), [])).toBe(true)
    expect(hayPocas([], filasRivales(datos))).toBe(true)
    expect(hayPocas([{ low_sample: false }], [])).toBe(false)
  })
})

describe('notaUnSoloIntento', () => {
  it('plural, singular y nada', () => {
    expect(notaUnSoloIntento(12)).toBe('Otros 12 rivales tuvieron un solo intento.')
    expect(notaUnSoloIntento(1)).toBe('Otro rival tuvo un solo intento.')
    expect(notaUnSoloIntento(0)).toBe('')
    expect(notaUnSoloIntento(undefined)).toBe('')
  })

  it('sin nadie en la lista no dice «otros»', () => {
    expect(notaUnSoloIntento(12, 0)).toBe('12 rivales tuvieron un solo intento.')
    expect(notaUnSoloIntento(1, 0)).toBe('Un rival tuvo un solo intento.')
  })
})
