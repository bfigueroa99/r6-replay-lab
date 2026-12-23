import { describe, expect, it } from 'vitest'

import { filasContraMedia, notaMedia } from './mediaDelMapa.js'

const mios = (extra = {}) => ({ rounds: 7, winrate: 57.1, kst_pct: 71.4, kpr: 0.71, rating: 1.31, ...extra })
const media = (extra = {}) => ({
  matches: 9,
  rounds: 63,
  winrate: 60.3,
  kst_pct: 41.3,
  kpr: 0.49,
  rating: 1.01,
  min_rounds: 15,
  ...extra,
})

describe('filasContraMedia', () => {
  it('cuatro cifras con signo, y puntos en los porcentajes', () => {
    const filas = filasContraMedia(mios(), media())
    expect(filas.map((f) => [f.etiqueta, f.esta, f.media, f.diferencia])).toEqual([
      ['Rondas ganadas', '57%', '60%', '-3 pts'],
      ['KST', '71%', '41%', '+30 pts'],
      ['KPR', '0.71', '0.49', '+0.22'],
      ['Rating', '1.31', '1.01', '+0.30'],
    ])
  })

  it('la diferencia es la de lo que se ve, ya redondeado', () => {
    // 71,4 - 40,6 da 30,8, pero en pantalla se resta 71 - 41
    const kst = filasContraMedia(mios(), media({ kst_pct: 40.6 })).find((f) => f.clave === 'kst_pct')
    expect(kst).toMatchObject({ esta: '71%', media: '41%', diferencia: '+30 pts' })
  })

  it('con 14 rondas de media no hay filas y con 15 si', () => {
    expect(filasContraMedia(mios(), media({ rounds: 14 }))).toEqual([])
    expect(filasContraMedia(mios(), media({ rounds: 15 }))).toHaveLength(4)
  })

  it('sin tus rondas o sin media no hay filas', () => {
    expect(filasContraMedia(mios({ rounds: 0 }), media())).toEqual([])
    expect(filasContraMedia(undefined, media())).toEqual([])
    expect(filasContraMedia(mios(), undefined)).toEqual([])
  })

  it('una cifra sin dato es un guion y no tiene diferencia', () => {
    const rating = filasContraMedia(mios({ rating: null }), media()).find((f) => f.clave === 'rating')
    expect(rating).toMatchObject({ esta: '—', media: '1.01', diferencia: '—' })
  })
})

describe('notaMedia', () => {
  it('con muestra dice de cuantas rondas y partidas sale la media', () => {
    expect(notaMedia(media(), 'Bank')).toBe('Tu media son 63 rondas de 9 partidas en Bank, sin contar esta.')
    expect(notaMedia(media({ rounds: 15, matches: 1 }), 'Bank')).toBe(
      'Tu media son 15 rondas de 1 partida en Bank, sin contar esta.',
    )
  })

  it('con poca muestra dice cuantas hay y cuantas faltan para comparar', () => {
    expect(notaMedia(media({ rounds: 7, matches: 1 }), 'Bank')).toBe(
      'Solo tienes 7 rondas más en Bank: hacen falta 15 para comparar.',
    )
    expect(notaMedia(media({ rounds: 1, matches: 1 }), 'Bank')).toBe(
      'Solo tienes 1 ronda más en Bank: hacen falta 15 para comparar.',
    )
  })

  it('sin otra partida en el mapa dice que es la primera, sin contar las excluidas', () => {
    expect(notaMedia(media({ rounds: 0, matches: 0 }), 'Bank')).toBe(
      'Es tu primera partida en Bank, sin contar las excluidas: todavía no hay con qué comparar.',
    )
  })
})
