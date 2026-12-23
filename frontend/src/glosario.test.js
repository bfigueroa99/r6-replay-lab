import { readFileSync } from 'node:fs'

import { describe, expect, it } from 'vitest'

import { GLOSARIO, entradaDe } from './glosario.js'

const METRICAS = readFileSync(new URL('../../docs/metricas.md', import.meta.url), 'utf8')

describe('GLOSARIO', () => {
  it('trae los ocho terminos en orden', () => {
    expect(GLOSARIO.map((e) => e.id)).toEqual([
      'kst',
      'apertura',
      'entry',
      'trade',
      'sin-trade',
      'ganada-devuelta',
      'perdida-vengada',
      'clutch',
    ])
  })

  it('cada termino tiene definicion de una linea', () => {
    for (const { termino, definicion } of GLOSARIO) {
      expect(termino.trim()).not.toBe('')
      expect(definicion.trim()).not.toBe('')
      expect(definicion).not.toContain('\n')
      expect(definicion.length).toBeLessThanOrEqual(160)
    }
  })

  it('los ids son unicos y sirven de ancla', () => {
    const ids = GLOSARIO.map((e) => e.id)
    expect(new Set(ids).size).toBe(ids.length)
    for (const id of ids) expect(id).toMatch(/^[a-z-]+$/)
  })

  it('cada entrada nombra su fila de metricas.md', () => {
    // si la fila cambia de nombre alla, este test avisa que el glosario quedo viejo
    for (const { fila } of GLOSARIO) expect(METRICAS).toContain(`| **${fila}** |`)
  })
})

describe('entradaDe', () => {
  it('devuelve la entrada de un id', () => {
    expect(entradaDe('kst')?.termino).toBe('KST')
  })

  it('devuelve null con un id que no existe', () => {
    expect(entradaDe('no-existe')).toBeNull()
    expect(entradaDe('')).toBeNull()
    expect(entradaDe(undefined)).toBeNull()
  })
})
