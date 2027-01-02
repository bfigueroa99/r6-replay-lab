import { describe, expect, it } from 'vitest'

import { filasPorLadoDeCompanero, textoCeldaLado, textoTuLado } from './companerosPorLado.js'

const lado = (rounds, winrate, rating, low_sample = false) => ({ rounds, winrate, rating, low_sample })
const vacio = lado(0, null, null)

describe('filasPorLadoDeCompanero', () => {
  it('aplana los dos lados con claves que la tabla puede ordenar', () => {
    const rows = [{ player_id: 7, username: 'Seba', rounds: 70, attack: lado(60, 58.3, 1.04), defense: lado(8, 25, 0.9, true) }]
    expect(filasPorLadoDeCompanero({ rows })).toEqual([
      {
        player_id: 7,
        username: 'Seba',
        rounds: 70,
        attack_winrate: 58.3,
        attack_rounds: 60,
        attack_rating: 1.04,
        attack_low: false,
        defense_winrate: 25,
        defense_rounds: 8,
        defense_rating: 0.9,
        defense_low: true,
      },
    ])
  })

  it('sin datos da una lista vacia', () => {
    expect(filasPorLadoDeCompanero(undefined)).toEqual([])
    expect(filasPorLadoDeCompanero({ rows: [] })).toEqual([])
  })
})

describe('textoCeldaLado', () => {
  it('lleva las rondas al lado del %', () => {
    expect(textoCeldaLado(58.3, 60)).toBe('58% (60)')
    expect(textoCeldaLado(0, 42)).toBe('0% (42)')
  })

  it('un lado sin rondas es una raya, no un 0%', () => {
    expect(textoCeldaLado(null, 0)).toBe('—')
  })

  it('un lado con rondas y ninguna con ganador dice cuántas son, sin 0%', () => {
    expect(textoCeldaLado(null, 12)).toBe('— (12)')
  })
})

describe('textoTuLado', () => {
  it('dice tus dos lados', () => {
    expect(textoTuLado({ attack: lado(100, 52.4, 1.02), defense: lado(90, 49, 0.98) })).toBe(
      'Tú, con todos: 52% en ataque (rating 1.02) y 49% en defensa (rating 0.98).',
    )
  })

  it('calla el lado sin rondas', () => {
    expect(textoTuLado({ attack: vacio, defense: lado(90, 49, 0.98) })).toBe(
      'Tú, con todos: 49% en defensa (rating 0.98).',
    )
  })

  it('calla el lado sin ninguna ronda con ganador', () => {
    expect(textoTuLado({ attack: lado(12, null, 1.1), defense: lado(90, 49, 0.98) })).toBe(
      'Tú, con todos: 49% en defensa (rating 0.98).',
    )
  })

  it('sin ningun lado no dice nada', () => {
    expect(textoTuLado({ attack: vacio, defense: vacio })).toBe('')
    expect(textoTuLado(undefined)).toBe('')
  })
})
