import { describe, expect, it } from 'vitest'

import { enlaceRondas, textoFiltros } from './exportarRondas.js'

describe('enlaceRondas', () => {
  it('sin filtros baja la tabla entera', () => {
    expect(enlaceRondas()).toBe('/api/export/?table=round_players')
    expect(enlaceRondas({})).toBe('/api/export/?table=round_players')
  })

  it('lleva los filtros puestos y se salta los vacios', () => {
    expect(enlaceRondas({ map: 'club-house', side: '', ranked_only: true, since: null })).toBe(
      '/api/export/?table=round_players&map=club-house&ranked_only=1',
    )
  })

  it('escapa lo que rompe una URL', () => {
    expect(enlaceRondas({ site: '1F Bar, 2F & "Office"' })).toBe(
      '/api/export/?table=round_players&site=1F+Bar%2C+2F+%26+%22Office%22',
    )
  })
})

describe('textoFiltros', () => {
  it('sin filtros no dice nada', () => {
    expect(textoFiltros()).toBe('')
    expect(textoFiltros({ map: '', ranked_only: false })).toBe('')
  })

  it('cuenta los que hay, con singular', () => {
    expect(textoFiltros({ side: 'Attack' })).toBe('Lleva el filtro que tienes puesto en las otras páginas.')
    expect(textoFiltros({ side: 'Attack', map: 'bank', operator: '' })).toBe(
      'Lleva los 2 filtros que tienes puestos en las otras páginas.',
    )
  })
})
