import { describe, expect, it } from 'vitest'

import { conTendencia, filasDeSerie, notaTendencia, valorTooltip } from './tendenciaPorPartida.js'

const WINRATE = { key: 'winrate', digitos: 0 }
const RATING = { key: 'rating', digitos: 2 }
const partida = (trend = null, extra = {}) => ({ rounds: 7, winrate: 57.1, rating: 1.234, trend, ...extra })
const partidas = (n) => Array.from({ length: n }, () => partida())

describe('filasDeSerie', () => {
  it('numera las partidas y arma la etiqueta con mapa, fecha y rondas', () => {
    const filas = filasDeSerie([
      { map: 'Bank', played_at: '2026-08-04T11:00:00', rounds: 7 },
      { map: 'Border', played_at: '2026-08-05T09:30:00', rounds: 1 },
    ])
    expect(filas.map((f) => [f.n, f.label])).toEqual([
      [1, 'Bank · 08-04 11:00 · 7 rondas'],
      [2, 'Border · 08-05 09:30 · 1 ronda'],
    ])
    expect(filasDeSerie(undefined)).toEqual([])
  })
})

describe('conTendencia', () => {
  it('alcanza con que una fila la traiga', () => {
    expect(conTendencia([partida(), partida({ rounds: 70 })])).toBe(true)
    expect(conTendencia(partidas(9))).toBe(false)
    expect(conTendencia([])).toBe(false)
  })
})

describe('notaTendencia', () => {
  it('sin tendencia dice cuantas partidas faltan', () => {
    expect(notaTendencia(partidas(7), 10)).toBe('Faltan 3 partidas para ver tu tendencia de 10.')
    expect(notaTendencia(partidas(9), 10)).toBe('Falta 1 partida para ver tu tendencia de 10.')
  })

  it('con tendencia dice que es la linea, que son los puntos y con cuantas rondas', () => {
    expect(notaTendencia([...partidas(9), partida({ rounds: 70 })], 10)).toBe(
      'Línea: tus últimas 10 partidas juntas (70 rondas en la última). Puntos: cada partida.',
    )
  })

  it('avisa bajo 30 rondas y no en 30', () => {
    const nota = (rounds) => notaTendencia([...partidas(9), partida({ rounds })], 10)
    expect(nota(29)).toContain('(29 rondas en la última, pocas rondas)')
    expect(nota(30)).not.toContain('pocas rondas')
  })
})

describe('valorTooltip', () => {
  it('pone la tendencia primero y la partida entre parentesis', () => {
    const fila = partida({ rounds: 70, winrate: 44.3, rating: 1.1 })
    expect(valorTooltip(fila, WINRATE, true)).toBe('44 (esta partida 57)')
    expect(valorTooltip(fila, RATING, true)).toBe('1.10 (esta partida 1.23)')
  })

  it('en las primeras partidas la tendencia todavia no existe', () => {
    expect(valorTooltip(partida(), WINRATE, true)).toBe('— (esta partida 57)')
  })

  it('sin tendencia en el grafico queda el valor solo', () => {
    expect(valorTooltip(partida(), WINRATE, false)).toBe('57')
  })
})
