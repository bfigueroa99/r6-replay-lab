import { describe, expect, it } from 'vitest'

import { filasQuienTeVenga } from './quienTeVenga.js'

const fila = (username, avenged, alive_not_avenged, avenge_rate) => ({
  player_id: username.length,
  username,
  avenged,
  alive_not_avenged,
  avenge_rate,
})

describe('filasQuienTeVenga', () => {
  it('sin sinergia devuelve lista vacia', () => {
    expect(filasQuienTeVenga(undefined)).toEqual([])
    expect(filasQuienTeVenga([])).toEqual([])
  })

  it('saca a quien nunca estaba vivo cuando caiste', () => {
    const filas = filasQuienTeVenga([fila('Ana', 0, 0, null), fila('Beto', 1, 1, 50)])
    expect(filas.map((f) => f.username)).toEqual(['Beto'])
  })

  it('ordena por tasa de mayor a menor y a igual tasa por nombre', () => {
    const filas = filasQuienTeVenga([
      fila('Zoe', 1, 3, 25),
      fila('Beto', 2, 2, 50),
      fila('Ana', 1, 1, 50),
    ])
    expect(filas.map((f) => f.username)).toEqual(['Ana', 'Beto', 'Zoe'])
  })

  it('conserva los conteos y la tasa de la API', () => {
    const [f] = filasQuienTeVenga([fila('Beto', 3, 1, 75)])
    expect(f).toMatchObject({ avenged: 3, alive_not_avenged: 1, avenge_rate: 75 })
  })
})
