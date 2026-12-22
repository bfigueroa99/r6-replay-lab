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
  const h2 = (texto) => ({ nivel: 'H2', texto })
  const h3 = (texto) => ({ nivel: 'H3', texto })

  test('el h3 de la tabla lleva delante el h2 de su panel', () => {
    expect(tituloCercano([h2('Compañeros'), h3('Clutches de tus compañeros')])).toBe(
      'Compañeros, Clutches de tus compañeros',
    )
  })

  test('dos paneles con el mismo h3 no quedan con el mismo nombre', () => {
    const morir = tituloCercano([h2('Estado al morir'), h3('Por estado exacto')])
    const matar = tituloCercano([h2('Estado al matar'), h3('Por estado exacto')])
    expect(morir).not.toBe(matar)
  })

  test('sin h3 propio queda el titulo del panel', () => {
    expect(tituloCercano([h2('Rondas que tu equipo ganó sin ti')])).toBe('Rondas que tu equipo ganó sin ti')
  })

  test('un h3 sin h2 delante queda solo', () => {
    expect(tituloCercano([h3('Por estado exacto')])).toBe('Por estado exacto')
  })

  test('un encabezado vacio no cuenta', () => {
    expect(tituloCercano([h2('Matriz de duelos'), h3('  ')])).toBe('Matriz de duelos')
  })

  test('sin encabezados no hay titulo', () => {
    expect(tituloCercano([])).toBe(null)
    expect(tituloCercano(undefined)).toBe(null)
  })
})
