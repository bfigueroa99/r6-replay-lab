import { describe, expect, test } from 'vitest'

import { desborda, etiquetaTabla } from './tablaDesplazable.js'

describe('desborda', () => {
  test('una tabla mas ancha que su caja desborda', () => {
    expect(desborda({ scrollWidth: 640, clientWidth: 358 })).toBe(true)
  })

  test('una tabla que entra justo no desborda', () => {
    expect(desborda({ scrollWidth: 358, clientWidth: 358 })).toBe(false)
  })

  test('un pixel de mas es redondeo de subpixeles, no desborde', () => {
    expect(desborda({ scrollWidth: 359, clientWidth: 358 })).toBe(false)
    expect(desborda({ scrollWidth: 360, clientWidth: 358 })).toBe(true)
  })

  test('sin elemento no desborda', () => {
    expect(desborda(null)).toBe(false)
    expect(desborda(undefined)).toBe(false)
  })
})

describe('etiquetaTabla', () => {
  const columnas = [{ label: 'Mapa' }, { label: 'Rondas' }, { label: 'Winrate' }]

  test('con el titulo del panel', () => {
    expect(etiquetaTabla('Por mapa', columnas)).toBe('Tabla: Por mapa')
  })

  test('un titulo con espacios de sobra se limpia', () => {
    expect(etiquetaTabla('  Por mapa \n', columnas)).toBe('Tabla: Por mapa')
  })

  test('sin titulo, las dos primeras columnas', () => {
    expect(etiquetaTabla(null, columnas)).toBe('Tabla: Mapa, Rondas')
    expect(etiquetaTabla('   ', columnas)).toBe('Tabla: Mapa, Rondas')
  })

  test('sin titulo ni columnas con nombre, solo Tabla', () => {
    expect(etiquetaTabla(null, [])).toBe('Tabla')
    expect(etiquetaTabla(undefined, undefined)).toBe('Tabla')
    expect(etiquetaTabla('', [{ label: '' }])).toBe('Tabla')
  })
})
