import { describe, expect, test } from 'vitest'

import { desborda, etiquetaTabla, tituloCercano } from './tablaDesplazable.js'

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

describe('tituloCercano', () => {
  test('gana el encabezado mas cercano antes de la tabla', () => {
    expect(tituloCercano(['Compañeros', 'Clutches de tus compañeros'])).toBe('Clutches de tus compañeros')
  })

  test('sin h3 propio queda el titulo del panel', () => {
    expect(tituloCercano(['Rondas que tu equipo ganó sin ti'])).toBe('Rondas que tu equipo ganó sin ti')
  })

  test('un encabezado vacio no cuenta', () => {
    expect(tituloCercano(['Matriz de duelos', '  '])).toBe('Matriz de duelos')
  })

  test('sin encabezados no hay titulo', () => {
    expect(tituloCercano([])).toBe(null)
    expect(tituloCercano(undefined)).toBe(null)
  })
})
