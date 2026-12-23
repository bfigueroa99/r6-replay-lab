/** Tests de las celdas "Mueres solo" y "vs resto" de Operadores (ficha 142). */

import { describe, expect, it } from 'vitest'

import { celdaMueresSolo, claseContraResto } from './muertesSolo.js'

describe('celdaMueresSolo', () => {
  it('da la tasa con su n de muertes', () => {
    expect(celdaMueresSolo({ untraded_death_pct: 75, deaths: 4 })).toBe('75% (de 4)')
  })

  it('redondea la tasa', () => {
    expect(celdaMueresSolo({ untraded_death_pct: 33.3, deaths: 3 })).toBe('33% (de 3)')
  })

  it('da una raya sin muertes', () => {
    expect(celdaMueresSolo({ untraded_death_pct: null, deaths: 0 })).toBe('—')
    expect(celdaMueresSolo({})).toBe('—')
  })
})

describe('claseContraResto', () => {
  it('menos muertes solo que el resto es verde', () => {
    expect(claseContraResto(-12.5)).toBe('chip win')
  })

  it('mas muertes solo que el resto es rojo', () => {
    expect(claseContraResto(20)).toBe('chip loss')
  })

  it('cero o casi cero no tiene color', () => {
    expect(claseContraResto(0)).toBe('chip')
    expect(claseContraResto(0.4)).toBe('chip')
    expect(claseContraResto(-0.4)).toBe('chip')
  })

  it('sin resto no hay chip', () => {
    expect(claseContraResto(null)).toBe('')
    expect(claseContraResto(undefined)).toBe('')
  })
})
