/** Tests del «N de M» de las rondas ganadas (ficha 191). */

import { describe, expect, it } from 'vitest'

import { deLasConGanador, textoRondas } from './rondasGanadas.js'

const fila = (rounds, rounds_decided, rounds_won) => ({ rounds, rounds_decided, rounds_won })

describe('textoRondas', () => {
  it('con ganador en todas dice ganadas de rondas', () => {
    expect(textoRondas(fila(9, 9, 5))).toBe('5 de 9')
    expect(textoRondas(fila(4, 4, 0))).toBe('0 de 4')
  })

  it('las que no tienen ganador salen del total y se dicen aparte', () => {
    expect(textoRondas(fila(203, 164, 87))).toBe('87 de 164 · 39 sin ganador')
  })

  it('sin ninguna con ganador no dice 0 de 0', () => {
    expect(textoRondas(fila(3, 0, 0))).toBe('3 sin ganador')
  })

  it('sin rondas queda como siempre', () => {
    expect(textoRondas(fila(0, 0, 0))).toBe('0 de 0')
  })
})

describe('deLasConGanador', () => {
  it('aclara de cuántas sale el porcentaje solo si no son todas', () => {
    expect(deLasConGanador(fila(203, 164, 87))).toBe(' de las 164 con ganador')
    expect(deLasConGanador(fila(203, 203, 87))).toBe('')
  })

  it('sin ninguna con ganador el porcentaje es una raya y no aclara nada', () => {
    expect(deLasConGanador(fila(3, 0, 0))).toBe('')
    expect(deLasConGanador({})).toBe('')
  })
})
