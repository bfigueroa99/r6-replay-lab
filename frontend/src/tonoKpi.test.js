import { describe, expect, it } from 'vitest'

import {
  REFERENCIAS_INICIO,
  REFERENCIA_DUELOS,
  UMBRAL_DUELOS,
  UMBRAL_INICIO,
  textoReferencia,
  tonoKpi,
} from './tonoKpi.js'

describe('tonoKpi', () => {
  it('el umbral alto del Inicio es verde con su marca', () => {
    expect(tonoKpi(55, UMBRAL_INICIO)).toEqual({ tono: 'good', marca: '▲' })
    expect(tonoKpi(54.9, UMBRAL_INICIO)).toEqual({ tono: '', marca: '' })
  })

  it('el umbral bajo del Inicio es rojo con su marca', () => {
    expect(tonoKpi(42, UMBRAL_INICIO)).toEqual({ tono: 'bad', marca: '▼' })
    expect(tonoKpi(42.1, UMBRAL_INICIO)).toEqual({ tono: '', marca: '' })
  })

  it('sin valor no hay tono ni marca', () => {
    expect(tonoKpi(null, UMBRAL_INICIO)).toEqual({ tono: '', marca: '' })
    expect(tonoKpi(undefined, UMBRAL_INICIO)).toEqual({ tono: '', marca: '' })
  })

  it('Duelos usa 50 y 40', () => {
    expect(tonoKpi(50, UMBRAL_DUELOS).tono).toBe('good')
    expect(tonoKpi(49.9, UMBRAL_DUELOS).tono).toBe('')
    expect(tonoKpi(40, UMBRAL_DUELOS).tono).toBe('bad')
    expect(tonoKpi(40.1, UMBRAL_DUELOS).tono).toBe('')
  })
})

describe('textoReferencia', () => {
  it('en porcentaje', () => {
    expect(textoReferencia({ alto: 55, bajo: 42 }, 'pct')).toBe('verde desde 55%, rojo hasta 42%')
  })

  it('en dos decimales', () => {
    expect(textoReferencia({ alto: 1.1, bajo: 0.84 }, 'ratio')).toBe('verde desde 1.10, rojo hasta 0.84')
  })

  it('al reves, cuando menos es mejor', () => {
    expect(textoReferencia({ alto: 45, bajo: 58, menosEsMejor: true }, 'pct')).toBe(
      'verde hasta 45%, rojo desde 58%',
    )
  })
})

describe('referencias de las tarjetas', () => {
  it('cada tarjeta dice el umbral en su unidad', () => {
    expect(REFERENCIAS_INICIO).toEqual({
      pct: 'verde desde 55%, rojo hasta 42%',
      kd: 'verde desde 1.10, rojo hasta 0.84',
      kpr: 'verde desde 0.92, rojo hasta 0.70',
      sinTrade: 'verde hasta 45%, rojo desde 58%',
    })
    expect(REFERENCIA_DUELOS).toBe('verde desde 50%, rojo hasta 40%')
  })
})
