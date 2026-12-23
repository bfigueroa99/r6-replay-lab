import { describe, expect, it } from 'vitest'

import { filasUltimaDeMitad } from './ultimaDeMitad.js'

const fila = (side, closer, rounds) => ({ side, closer, rounds, decided: rounds, won: rounds, winrate: rounds ? 100 : null })

const ataque = [fila('Attack', 'last', 2), fila('Attack', 'rest', 4)]
const defensa = [fila('Defense', 'last', 0), fila('Defense', 'rest', 6)]

describe('filasUltimaDeMitad', () => {
  it('nombra cada fila con su lado y conserva el orden de la API', () => {
    const filas = filasUltimaDeMitad([...ataque, ...defensa])
    expect(filas.map((f) => [f.orden, f.clave, f.tramo, f.rounds])).toEqual([
      [0, 'Attack-last', 'Ataque: última antes del cambio', 2],
      [1, 'Attack-rest', 'Ataque: resto', 4],
      [2, 'Defense-last', 'Defensa: última antes del cambio', 0],
      [3, 'Defense-rest', 'Defensa: resto', 6],
    ])
  })

  it('con filtro de lado queda una sola pareja', () => {
    expect(filasUltimaDeMitad(ataque).map((f) => f.clave)).toEqual(['Attack-last', 'Attack-rest'])
  })

  it('sin ninguna última no hay filas: el resto solo no compara nada', () => {
    expect(filasUltimaDeMitad(defensa)).toEqual([])
    expect(filasUltimaDeMitad([])).toEqual([])
    expect(filasUltimaDeMitad(undefined)).toEqual([])
  })
})
