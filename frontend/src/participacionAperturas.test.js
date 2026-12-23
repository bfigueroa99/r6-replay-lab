/** Tests de la columna "En la apertura" y su nota en Operadores (ficha 158). */

import { describe, expect, it } from 'vitest'

import { celdaParticipacion, pocasRondas, textoParticipacion } from './participacionAperturas.js'

const fila = (rounds, opening_duels, opening_kills = 0) => ({ rounds, opening_duels, opening_kills })

describe('celdaParticipacion', () => {
  it('da la tasa redondeada con su n de aperturas', () => {
    expect(celdaParticipacion({ opening_duel_rate: 10.3, opening_duels: 4 })).toBe('10% (4)')
    expect(celdaParticipacion({ opening_duel_rate: 35.9, opening_duels: 14 })).toBe('36% (14)')
  })

  it('sin aperturas es 0%, no una raya: esas rondas se jugaron', () => {
    expect(celdaParticipacion({ opening_duel_rate: 0, opening_duels: 0 })).toBe('0% (0)')
  })

  it('sin dato da una raya', () => {
    expect(celdaParticipacion({ opening_duel_rate: null, opening_duels: 0 })).toBe('—')
    expect(celdaParticipacion({})).toBe('—')
  })
})

describe('pocasRondas', () => {
  it('avisa con 11 y no con 12', () => {
    expect(pocasRondas(fila(11, 3))).toBe(true)
    expect(pocasRondas(fila(12, 3))).toBe(false)
  })

  it('sin rondas no hay muestra de la que avisar', () => {
    expect(pocasRondas(fila(0, 0))).toBe(false)
    expect(pocasRondas(undefined)).toBe(false)
  })
})

describe('textoParticipacion', () => {
  it('suma las filas del lado y dice cuantas ganaste', () => {
    expect(textoParticipacion([fila(39, 4, 0), fila(39, 14, 9), fila(38, 4, 0)])).toBe(
      'Estuviste en el primer duelo en 22 de tus 116 rondas (19%) y ganaste 9 de esos 22.',
    )
  })

  it('pondera por rondas: no promedia los porcentajes de los operadores', () => {
    // 100% de 2 rondas y 0% de 98: el promedio de los dos daria 50%
    expect(textoParticipacion([fila(2, 2, 1), fila(98, 0)])).toBe(
      'Estuviste en el primer duelo en 2 de tus 100 rondas (2%) y ganaste 1 de esos 2.',
    )
  })

  it('sin aperturas no habla de cuantas ganaste', () => {
    expect(textoParticipacion([fila(20, 0)])).toBe('Estuviste en el primer duelo en 0 de tus 20 rondas (0%).')
  })

  it('un solo duelo va en singular', () => {
    expect(textoParticipacion([fila(20, 1, 1)])).toBe('Estuviste en el primer duelo en 1 de tus 20 rondas (5%) y lo ganaste.')
    expect(textoParticipacion([fila(20, 1, 0)])).toBe('Estuviste en el primer duelo en 1 de tus 20 rondas (5%) y lo perdiste.')
  })

  it('sin rondas no dice nada', () => {
    expect(textoParticipacion([])).toBe('')
    expect(textoParticipacion(undefined)).toBe('')
    expect(textoParticipacion([fila(0, 0)])).toBe('')
  })
})
