import { describe, expect, it } from 'vitest'

import { filasDeCierre, hayCierres, textoCelda } from './cierreDeRonda.js'

const fila = (side, extra = {}) => ({
  side,
  won_rounds: 0,
  closed: 0,
  closed_pct: null,
  lost_rounds: 0,
  last_to_fall: 0,
  last_to_fall_pct: null,
  ...extra,
})

const datos = (ataque = {}, defensa = {}, total = {}) => ({
  sides: [fila('Attack', ataque), fila('Defense', defensa), fila('total', total)],
  unknown: 0,
})

describe('hayCierres', () => {
  it('sin datos o sin rondas que cuenten, no', () => {
    expect(hayCierres(undefined)).toBe(false)
    expect(hayCierres({})).toBe(false)
    expect(hayCierres(datos())).toBe(false)
  })

  it('con una ganada o una perdida que cuenta, si', () => {
    expect(hayCierres(datos({}, {}, { won_rounds: 1 }))).toBe(true)
    expect(hayCierres(datos({}, {}, { lost_rounds: 2 }))).toBe(true)
  })
})

describe('filasDeCierre', () => {
  it('Ataque, Defensa y Total en ese orden, con su etiqueta', () => {
    const filas = filasDeCierre(datos())
    expect(filas.map((f) => f.label)).toEqual(['Ataque', 'Defensa', 'Total'])
    expect(filas.map((f) => f.orden)).toEqual([0, 1, 2])
  })

  it('avisa con 29 rondas en una mitad y no con 30', () => {
    const [ataque, defensa] = filasDeCierre(datos({ won_rounds: 29 }, { won_rounds: 30, lost_rounds: 30 }))
    expect(ataque.poca).toBe(true)
    expect(defensa.poca).toBe(false)
  })

  it('una mitad sin rondas no avisa', () => {
    expect(filasDeCierre(datos({ won_rounds: 0, lost_rounds: 40 }))[0].poca).toBe(false)
  })
})

describe('textoCelda', () => {
  it('conteo, rondas y porcentaje redondeado', () => {
    expect(textoCelda(12, 30, 40)).toBe('12 de 30 (40%)')
    expect(textoCelda(2, 3, 66.7)).toBe('2 de 3 (67%)')
  })

  it('raya sin rondas', () => {
    expect(textoCelda(0, 0, null)).toBe('—')
  })
})
