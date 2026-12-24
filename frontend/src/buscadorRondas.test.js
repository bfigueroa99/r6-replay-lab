import { describe, expect, it } from 'vitest'

import {
  TIPOS,
  claveDeBusqueda,
  filasDeRondas,
  muestraWinrate,
  resumen,
  rutaDeTipo,
  tipoDeRuta,
} from './buscadorRondas.js'

const datos = (extra) => ({ total: 40, decided: 40, won: 18, winrate: 45, ...extra })

describe('tipo en la ruta', () => {
  it('ida y vuelta de cada tipo', () => {
    expect(TIPOS).toHaveLength(8)
    for (const { value } of TIPOS) expect(rutaDeTipo(value)).toBe(`/rondas/${value}`)
    for (const { value } of TIPOS) expect(tipoDeRuta(value)).toBe(value)
  })

  it('sin tipo o con uno inventado son todas', () => {
    expect(rutaDeTipo('')).toBe('/rondas')
    for (const malo of [undefined, '', 'inventado', 'TRES-BAJAS', 'toString']) expect(tipoDeRuta(malo)).toBe('')
  })
})

describe('muestraWinrate', () => {
  it('se esconde donde la definicion ya fija el resultado', () => {
    expect(muestraWinrate('', '')).toBe(true)
    expect(muestraWinrate('apertura-perdida', '')).toBe(true)
    expect(muestraWinrate('clutch-ganado', '')).toBe(false)
    expect(muestraWinrate('clutch-perdido', '')).toBe(false)
    expect(muestraWinrate('perdida-vivo', '')).toBe(false)
    expect(muestraWinrate('apertura-perdida', 'ganada')).toBe(false)
    expect(muestraWinrate('', 'perdida')).toBe(false)
  })
})

describe('resumen', () => {
  it('dice cuantas son y tu winrate con su cuenta', () => {
    expect(resumen(datos(), '', '')).toBe('40 rondas · ganaste el 45% (18 de 40).')
  })

  it('las sin ganador se cuentan aparte, en singular y en plural', () => {
    expect(resumen(datos({ total: 41 }), '', '')).toBe('41 rondas · ganaste el 45% (18 de 40) · 1 sin ganador.')
    expect(resumen(datos({ total: 42 }), '', '')).toBe('42 rondas · ganaste el 45% (18 de 40) · 2 sin ganador.')
  })

  it('avisa con menos de 30 rondas con ganador, no con 30', () => {
    expect(resumen(datos({ total: 30, decided: 30, won: 15, winrate: 50 }), '', '')).toBe(
      '30 rondas · ganaste el 50% (15 de 30).',
    )
    expect(resumen(datos({ total: 40, decided: 29, won: 15, winrate: 51.7 }), '', '')).toBe(
      '40 rondas · ganaste el 52% (15 de 29), pocas rondas · 11 sin ganador.',
    )
  })

  it('una sola ronda va en singular', () => {
    expect(resumen(datos({ total: 1, decided: 1, won: 1, winrate: 100 }), '', '')).toBe(
      '1 ronda · ganaste el 100% (1 de 1), pocas rondas.',
    )
  })

  it('sin winrate que mostrar queda solo la cuenta', () => {
    expect(resumen(datos({ total: 2, decided: 2, won: 2, winrate: 100 }), 'clutch-ganado', '')).toBe('2 rondas.')
    expect(resumen(datos({ total: 3, decided: 2, won: 2, winrate: 100 }), 'clutch-ganado', '')).toBe(
      '3 rondas · 1 sin ganador.',
    )
    expect(resumen(datos({ won: 0, winrate: 0 }), 'clutch-perdido', '')).toBe('40 rondas.')
    expect(resumen(datos(), '', 'ganada')).toBe('40 rondas.')
    expect(resumen(datos({ total: 2, decided: 0, won: 0, winrate: null }), '', '')).toBe('2 rondas · 2 sin ganador.')
    expect(resumen(datos({ total: 0, decided: 0, won: 0, winrate: null }), '', '')).toBe('0 rondas.')
    expect(resumen(null, '', '')).toBe('0 rondas.')
  })
})

describe('claveDeBusqueda', () => {
  it('cambia con el tipo, el resultado y tambien con los filtros de ronda', () => {
    const base = claveDeBusqueda({ map: 'bank' }, '', '')
    expect(claveDeBusqueda({ map: 'bank', side: '' }, '', '')).toBe(base)
    for (const otra of [
      claveDeBusqueda({ map: 'bank', side: 'Attack' }, '', ''),
      claveDeBusqueda({ map: 'bank', operator: 'Ash' }, '', ''),
      claveDeBusqueda({ map: 'bank', site: '1F Bar' }, '', ''),
      claveDeBusqueda({ map: 'bank' }, 'tres-bajas', ''),
      claveDeBusqueda({ map: 'bank' }, '', 'ganada'),
    ]) {
      expect(otra).not.toBe(base)
    }
  })
})

describe('claveDeBusqueda y el orden', () => {
  it('no depende del orden en que se eligieron los filtros', () => {
    expect(claveDeBusqueda({ side: 'Attack', map: 'bank' }, '', '')).toBe(
      claveDeBusqueda({ map: 'bank', side: 'Attack' }, '', ''),
    )
  })
})

describe('filasDeRondas', () => {
  it('conserva el orden de la API y arma lo que se lee', () => {
    const api = { match_id: 7, number: 0, played_at: '2026-09-01T20:05:33', map: 'Bank', died: true, won: null }
    const filas = filasDeRondas([api, { ...api, number: 4, died: false, won: true }, { ...api, number: 5, won: false }])
    expect(filas.map((f) => [f.orden, f.clave, f.ronda, f.fecha, f.muerte, f.resultado])).toEqual([
      [0, '7-0', 1, '2026-09-01 20:05', 'Sí', 'Sin ganador'],
      [1, '7-4', 5, '2026-09-01 20:05', 'No', 'Ganada'],
      [2, '7-5', 6, '2026-09-01 20:05', 'Sí', 'Perdida'],
    ])
    expect(filasDeRondas(undefined)).toEqual([])
  })
})
