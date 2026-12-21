import { describe, expect, it } from 'vitest'

import { esVentajaTirada, textoVentajaTirada } from './ventajaTiradaDetalle.js'

describe('esVentajaTirada', () => {
  it('ganada con ventaja no es tirada', () => {
    expect(esVentajaTirada({ my_team_won: true, max_advantage: 2 })).toBe(false)
  })
  it('perdida con ventaja es tirada', () => {
    expect(esVentajaTirada({ my_team_won: false, max_advantage: 1 })).toBe(true)
  })
  it('perdida sin ventaja no es tirada', () => {
    for (const max_advantage of [0, -1, null]) {
      expect(esVentajaTirada({ my_team_won: false, max_advantage })).toBe(false)
    }
  })
  it('sin ganador no es tirada', () => {
    expect(esVentajaTirada({ my_team_won: null, max_advantage: 2 })).toBe(false)
    expect(esVentajaTirada(undefined)).toBe(false)
  })
})

describe('textoVentajaTirada', () => {
  it('el texto lleva el signo y la ventaja', () => {
    expect(textoVentajaTirada({ my_team_won: false, max_advantage: 1 })).toBe('Ventaja tirada: +1')
    expect(textoVentajaTirada({ my_team_won: false, max_advantage: 2 })).toBe('Ventaja tirada: +2')
  })
  it('vacio si no es tirada', () => {
    expect(textoVentajaTirada({ my_team_won: true, max_advantage: 2 })).toBe('')
  })
})
