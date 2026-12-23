import { describe, expect, it } from 'vitest'

import { columnasDeSemana, filasMapasPorSemana, hayHuecos } from './mapasPorSemana.js'

const semanas = (...inicios) => inicios.map((start) => ({ start, matches: 3 }))
const mapa = (extra = {}) => ({ slug: 'bank', map_id: 5, map: 'Bank', weeks: [2, 0], matches: 2, decided: 2, ...extra })

describe('columnasDeSemana', () => {
  it('una columna por semana, con la fecha del lunes', () => {
    expect(
      columnasDeSemana([
        { start: '2026-07-27', matches: 10 },
        { start: '2026-08-03', matches: 1 },
      ]),
    ).toEqual([
      { key: 's0', label: '27-07', help: 'Semana del lunes 27-07-2026: 10 partidas' },
      { key: 's1', label: '03-08', help: 'Semana del lunes 03-08-2026: 1 partida' },
    ])
  })

  it('sin datos no hay columnas', () => {
    expect(columnasDeSemana(undefined)).toEqual([])
  })
})

describe('filasMapasPorSemana', () => {
  it('sin datos no hay filas', () => {
    expect(filasMapasPorSemana(undefined)).toEqual([])
    expect(filasMapasPorSemana({ weeks: [], maps: [] })).toEqual([])
  })

  it('cada conteo queda en la clave de su columna', () => {
    const [fila] = filasMapasPorSemana({ weeks: semanas('2026-07-27', '2026-08-03'), maps: [mapa()] })
    expect([fila.s0, fila.s1]).toEqual([2, 0])
  })

  it('dos versiones de un mapa llevan claves distintas', () => {
    const filas = filasMapasPorSemana({ maps: [mapa(), mapa({ map_id: 6 })] })
    expect(new Set(filas.map((f) => f.clave)).size).toBe(2)
  })

  it('marca la muestra chica con menos de 10 con resultado, y no sin ninguna', () => {
    const filas = filasMapasPorSemana({ maps: [0, 1, 9, 10].map((decided) => mapa({ decided })) })
    expect(filas.map((f) => f.poca)).toEqual([false, true, true, false])
  })
})

describe('hayHuecos', () => {
  it('semanas seguidas, tambien entre dos años', () => {
    expect(hayHuecos(semanas('2025-12-22', '2025-12-29', '2026-01-05'))).toBe(false)
  })

  it('el cambio de hora no cuenta como hueco', () => {
    expect(hayHuecos(semanas('2026-03-23', '2026-03-30', '2026-04-06'))).toBe(false)
    expect(hayHuecos(semanas('2026-10-19', '2026-10-26', '2026-11-02'))).toBe(false)
  })

  it('una semana sin partidas en el medio', () => {
    expect(hayHuecos(semanas('2026-07-27', '2026-08-03', '2026-08-17'))).toBe(true)
  })

  it('con una semana o ninguna no hay hueco', () => {
    expect(hayHuecos(semanas('2026-07-27'))).toBe(false)
    expect(hayHuecos(undefined)).toBe(false)
  })
})
