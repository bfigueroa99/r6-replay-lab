import { describe, expect, it } from 'vitest'

import { filasVivoEnPerdidas, textoTuyo } from './vivoEnPerdidas.js'

const data = {
  min_rounds: 10,
  me: { lost_rounds: 12, alive_at_end: 3, pct: 25 },
  mates: [
    { player_id: 7, username: 'Seba', lost_rounds: 12, alive_at_end: 5, pct: 41.7, me_alive: 3, me_pct: 25, low_sample: false },
    { player_id: 9, username: 'Nico', lost_rounds: 4, alive_at_end: 1, pct: 25, me_alive: 0, me_pct: 0, low_sample: true },
  ],
}

describe('filasVivoEnPerdidas', () => {
  it('mapea los compañeros en el orden de la API', () => {
    const filas = filasVivoEnPerdidas(data)
    expect(filas).toEqual([
      { clave: 7, playerId: 7, nombre: 'Seba', lost_rounds: 12, alive_at_end: 5, pct: 41.7, me_pct: 25, low_sample: false, orden: 0 },
      { clave: 9, playerId: 9, nombre: 'Nico', lost_rounds: 4, alive_at_end: 1, pct: 25, me_pct: 0, low_sample: true, orden: 1 },
    ])
  })

  it('sin datos da una lista vacia', () => {
    expect(filasVivoEnPerdidas(undefined)).toEqual([])
    expect(filasVivoEnPerdidas({ ...data, mates: [] })).toEqual([])
  })
})

describe('textoTuyo', () => {
  it('sin perdidas no hay texto', () => {
    expect(textoTuyo(undefined)).toBeNull()
    expect(textoTuyo({ lost_rounds: 0, alive_at_end: 0, pct: null })).toBeNull()
  })

  it('con una sola perdida va en singular', () => {
    expect(textoTuyo({ lost_rounds: 1, alive_at_end: 1, pct: 100 })).toBe(
      'Terminaste vivo en 1 de 1 ronda perdida (100%).',
    )
  })

  it('con varias dice cuantas y el porcentaje', () => {
    expect(textoTuyo({ lost_rounds: 87, alive_at_end: 12, pct: 13.8 })).toBe(
      'Terminaste vivo en 12 de tus 87 rondas perdidas (14%).',
    )
  })
})
