/** Tests de "Sitios de esta partida", en el detalle (ficha 173). */

import { describe, expect, it } from 'vitest'

import { filasSitios, hayPocas, haySinHistorial, textoHistorial } from './sitiosDePartida.js'

const historial = (rounds, winrate, low_sample, rounds_decided = rounds) => ({ rounds, rounds_decided, winrate, low_sample })
const fila = (site, side, history) => ({ site, side, rounds: 2, won: 1, lost: 1, history })

describe('textoHistorial', () => {
  it('dice el winrate y de cuántas rondas sale', () => {
    expect(textoHistorial(historial(40, 52.5, false))).toBe('53% de 40')
  })

  it('marca con * las pocas, también en 0 %', () => {
    expect(textoHistorial(historial(12, 0, true))).toBe('0% de 12*')
  })

  it('cuenta las que tienen ganador y pone las otras aparte', () => {
    expect(textoHistorial(historial(16, 50, false, 6))).toBe('50% de 6 · 10 sin ganador')
    expect(textoHistorial(historial(12, 50, true, 8))).toBe('50% de 8 · 4 sin ganador*')
  })

  it('sin ninguna ronda es una raya, sin *', () => {
    expect(textoHistorial(historial(0, null, true))).toBe('—')
    expect(textoHistorial(undefined)).toBe('—')
  })
})

describe('historial sin ninguna ronda con ganador', () => {
  it('dice cuántas son, y no pide la nota del *', () => {
    expect(textoHistorial(historial(3, null, true, 0))).toBe('3 sin ganador')
    const sinGanador = [fila('A', 'Attack', historial(3, null, true, 0))]
    expect(hayPocas(sinGanador)).toBe(false)
    expect(haySinHistorial(sinGanador)).toBe(false)
  })
})

describe('filasSitios', () => {
  it('conserva el orden de la API y separa los lados de un sitio', () => {
    const filas = filasSitios({ rows: [fila('B', 'Defense', historial(1, 0, true)), fila('A', 'Attack', historial(0, null, true)), fila('A', 'Defense', historial(20, 50, false))] })
    expect(filas.map((f) => [f.clave, f.orden, f.historial])).toEqual([
      ['B|Defense', 0, '0% de 1*'],
      ['A|Attack', 1, '—'],
      ['A|Defense', 2, '50% de 20'],
    ])
  })

  it('sin la clave o sin filas da una lista vacía', () => {
    expect(filasSitios(undefined)).toEqual([])
    expect(filasSitios({ rows: [] })).toEqual([])
  })
})

describe('las notas del pie', () => {
  const pocas = fila('A', 'Attack', historial(12, 0, true))
  const nunca = fila('B', 'Attack', historial(0, null, true))
  const bastantes = fila('C', 'Attack', historial(15, 100, false))

  it('el * no cuenta los sitios sin historial', () => {
    expect(hayPocas([nunca, bastantes])).toBe(false)
    expect(hayPocas([nunca, pocas])).toBe(true)
  })

  it('la raya se explica solo si hay alguna', () => {
    expect(haySinHistorial([pocas, bastantes])).toBe(false)
    expect(haySinHistorial([pocas, nunca])).toBe(true)
  })
})
