import { describe, expect, it } from 'vitest'

import { busquedaDeUrl, enlaceDeRecorrido, paramsDelTramo, ubicar, vueltaALaLista } from './recorridoRondas.js'

const busqueda = (extra) => ({ tipo: 'apertura-perdida', resultado: '', filtros: {}, ...extra })
/** Un tramo de `/api/rounds/`: dos rondas por partida, de la mas nueva a la mas vieja. */
const tramo = (offset, cuantas, total) => ({
  offset,
  total,
  rounds: Array.from({ length: cuantas }, (_, i) => ({ match_id: 100 - Math.floor(i / 2), number: 5 - (i % 2) })),
})
const partes = (enlace) => {
  const url = new URL(enlace, 'http://x')
  return { ruta: url.pathname, search: url.search, hash: url.hash }
}

describe('enlace y vuelta', () => {
  it('el enlace lleva el tipo, el lugar, el resultado, los filtros y la ronda', () => {
    const enlace = enlaceDeRecorrido(
      { match_id: 27, number: 3 },
      busqueda({ resultado: 'perdida', filtros: { side: 'Defense' } }),
      2,
    )
    expect(enlace).toBe('/partidas/27?rondas=apertura-perdida&lugar=2&resultado=perdida&side=Defense#ronda-4')
  })

  it('ida y vuelta, tambien sin tipo y con un sitio con coma y tilde', () => {
    for (const buscada of [
      busqueda(),
      busqueda({ tipo: '' }),
      busqueda({ resultado: 'ganada', filtros: { side: 'Attack', site: '1F Salón, 2F Baño', ranked_only: true } }),
    ]) {
      const { search } = partes(enlaceDeRecorrido({ match_id: 1, number: 0 }, buscada, 7))
      expect(busquedaDeUrl(search)).toEqual({ ...buscada, lugar: 7 })
    }
  })

  it('sin una busqueda valida no hay recorrido', () => {
    for (const mala of [
      '',
      '?lugar=3',
      '?rondas=nada&lugar=3',
      '?rondas=&lugar=3',
      '?rondas=todas',
      '?rondas=todas&lugar=',
      '?rondas=todas&lugar=0',
      '?rondas=todas&lugar=-1',
      '?rondas=todas&lugar=1.5',
      '?rondas=todas&lugar=abc',
      '?rondas=todas&lugar=99999999',
    ]) {
      expect(busquedaDeUrl(mala), mala).toBeNull()
    }
  })

  it('un resultado o un filtro inventado se ignora', () => {
    expect(busquedaDeUrl('?rondas=todas&lugar=1&resultado=x&side=Medio')).toEqual({
      tipo: '',
      resultado: '',
      filtros: {},
      lugar: 1,
    })
  })
})

describe('paramsDelTramo', () => {
  it('pide quince rondas a cada lado con los filtros de la busqueda', () => {
    expect(paramsDelTramo(busqueda({ resultado: 'ganada', filtros: { side: 'Attack' }, lugar: 51 }))).toEqual({
      side: 'Attack',
      kind: 'apertura-perdida',
      result: 'ganada',
      limit: 31,
      offset: 35,
    })
  })

  it('cerca del principio el offset no es negativo', () => {
    for (const lugar of [1, 16]) expect(paramsDelTramo(busqueda({ lugar })).offset).toBe(0)
    expect(paramsDelTramo(busqueda({ lugar: 17 })).offset).toBe(1)
  })
})

describe('ubicar', () => {
  it('en el medio da el lugar, la ronda y las dos vecinas, tambien de otra partida', () => {
    const donde = ubicar(tramo(35, 31, 80), '99', '#ronda-6', busqueda({ lugar: 38 }))
    expect(donde).toMatchObject({ lugar: 38, total: 80, ronda: 6 })
    expect(partes(donde.anterior)).toEqual({
      ruta: '/partidas/100',
      search: '?rondas=apertura-perdida&lugar=37',
      hash: '#ronda-5',
    })
    expect(partes(donde.siguiente)).toEqual({
      ruta: '/partidas/99',
      search: '?rondas=apertura-perdida&lugar=39',
      hash: '#ronda-5',
    })
  })

  it('en la primera no hay anterior y en la ultima no hay siguiente', () => {
    const primera = ubicar(tramo(0, 4, 4), 100, '#ronda-6', busqueda({ lugar: 1 }))
    expect(primera.anterior).toBeNull()
    expect(primera.siguiente).toContain('lugar=2')
    const ultima = ubicar(tramo(0, 4, 4), 99, '#ronda-5', busqueda({ lugar: 4 }))
    expect(ultima.lugar).toBe(4)
    expect(ultima.siguiente).toBeNull()
  })

  it('si la lista se corrio, manda donde esta la ronda y no el lugar de la URL', () => {
    const donde = ubicar(tramo(0, 10, 10), 99, '#ronda-6', busqueda({ lugar: 5 }))
    expect(donde.lugar).toBe(3)
    expect(donde.siguiente).toContain('lugar=4')
  })

  it('sin datos, sin ancla o con la ronda fuera de la lista no hay lugar', () => {
    const buscada = busqueda({ lugar: 1 })
    expect(ubicar(null, 100, '#ronda-6', buscada)).toBeNull()
    expect(ubicar(tramo(0, 4, 4), 100, '', buscada)).toBeNull()
    expect(ubicar(tramo(0, 4, 4), 100, '#ronda-1', buscada)).toBeNull()
    expect(ubicar(tramo(0, 4, 4), 7, '#ronda-6', buscada)).toBeNull()
  })
})

describe('vueltaALaLista', () => {
  it('vuelve al tipo, los filtros, el resultado y la pagina del lugar', () => {
    const buscada = busqueda({ resultado: 'ganada', filtros: { side: 'Attack' } })
    expect(vueltaALaLista(buscada, 51, 50)).toEqual({
      to: { pathname: '/rondas/apertura-perdida', search: '?side=Attack' },
      state: { resultado: 'ganada', offset: 50, filtrosExactos: true },
    })
    expect(vueltaALaLista(buscada, 50, 50).state.offset).toBe(0)
    expect(vueltaALaLista(busqueda({ tipo: '' }), 1, 50).to).toEqual({ pathname: '/rondas', search: '' })
  })
})
