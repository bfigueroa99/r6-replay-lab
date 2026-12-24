import { describe, expect, it } from 'vitest'

import { resumenFaltantes, textoFaltantes } from './rondasQueFaltan.js'

const fila = (campos) => ({ rounds: 5, missing_start: 0, missing_middle: [], maybe_end: false, ...campos })

describe('textoFaltantes', () => {
  it('nombra las del medio', () => {
    expect(textoFaltantes(fila({ missing_middle: ['R3'] }))).toBe('Falta R3')
    expect(textoFaltantes(fila({ missing_middle: ['R3', 'R5'] }))).toBe('Faltan R3 y R5')
    expect(textoFaltantes(fila({ missing_middle: ['R2', 'R3', 'R5'] }))).toBe('Faltan R2, R3 y R5')
  })

  it('cuenta las del principio', () => {
    expect(textoFaltantes(fila({ missing_start: 1 }))).toBe('Falta la primera')
    expect(textoFaltantes(fila({ missing_start: 2 }))).toBe('Faltan las 2 primeras')
  })

  it('el final es una sospecha', () => {
    expect(textoFaltantes(fila({ maybe_end: true }))).toBe('Puede faltar el final, o alguien abandonó')
  })

  it('une lo que falta en el orden de la partida', () => {
    expect(textoFaltantes(fila({ missing_start: 2, missing_middle: ['R5'], maybe_end: true }))).toBe(
      'Faltan las 2 primeras · Falta R5 · Puede faltar el final, o alguien abandonó',
    )
  })

  it('sin ninguna ronda lo dice', () => {
    expect(textoFaltantes(fila({ rounds: 0 }))).toBe('No quedó ninguna ronda')
  })
})

describe('resumenFaltantes', () => {
  it('singular y plural', () => {
    expect(resumenFaltantes([fila()])).toBe('1 partida')
    expect(resumenFaltantes([fila(), fila(), fila()])).toBe('3 partidas')
  })
})
