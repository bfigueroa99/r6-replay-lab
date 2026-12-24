import { describe, expect, it } from 'vitest'

import { csvText } from './components/ui.jsx'
import { traerTodo } from './traerTodo.js'

const CAMBIO = 'La lista cambió mientras se bajaba. Prueba de nuevo.'

const filas = (n) => Array.from({ length: n }, (_, i) => ({ id: n - i, map: `Mapa ${n - i}` }))

/** Una API que pagina `todas` como `/api/matches/` y anota lo que le piden. */
function api(todas, cambiar = (respuesta) => respuesta) {
  const pedidos = []
  const pedir = async (offset, limit) => {
    pedidos.push([offset, limit])
    const respuesta = { total: todas.length, limit, offset, matches: todas.slice(offset, offset + limit) }
    return cambiar(respuesta, pedidos.length)
  }
  return { pedidos, traer: () => traerTodo(pedir, { lista: 'matches', clave: (fila) => fila.id }) }
}

describe('traerTodo', () => {
  it('junta las paginas de a 200, en el orden de la API', async () => {
    const todas = filas(450)
    const { pedidos, traer } = api(todas)
    expect(await traer()).toEqual(todas)
    expect(pedidos).toEqual([[0, 200], [200, 200], [400, 200]])
  })

  it('no pide de mas cuando la ultima pagina viene justa', async () => {
    const { pedidos, traer } = api(filas(200))
    expect(await traer()).toHaveLength(200)
    expect(pedidos).toEqual([[0, 200]])
  })

  it('pide una pagina detras de otra, no todas a la vez', async () => {
    let enVuelo = 0
    let maximo = 0
    const todas = filas(450)
    await traerTodo(
      async (offset, limit) => {
        enVuelo += 1
        maximo = Math.max(maximo, enVuelo)
        await new Promise((listo) => setTimeout(listo))
        enVuelo -= 1
        return { total: 450, matches: todas.slice(offset, offset + limit) }
      },
      { lista: 'matches', clave: (fila) => fila.id },
    )
    expect(maximo).toBe(1)
  })

  it('no entrega nada si el total cambia entre pedidos', async () => {
    const { traer } = api(filas(450), (r, pedido) => (pedido === 2 ? { ...r, total: 451 } : r))
    await expect(traer()).rejects.toThrow(CAMBIO)
  })

  it('una partida borrada a mitad de camino no pasa por completa', async () => {
    // las filas cuadran con el total nuevo y ninguna se repite: falta la 50, que se corrio a la pagina ya leida
    const { traer } = api(filas(450), (r, pedido) =>
      pedido === 3 ? { ...r, total: 449, matches: r.matches.slice(1) } : r,
    )
    await expect(traer()).rejects.toThrow(CAMBIO)
  })

  it('no entrega filas repetidas: las paginas se corrieron', async () => {
    const { traer } = api(filas(300), (r, pedido) =>
      pedido === 2 ? { ...r, matches: [{ id: 101, map: 'Mapa 101' }, ...r.matches.slice(0, -1)] } : r,
    )
    await expect(traer()).rejects.toThrow(CAMBIO)
  })

  it('una pagina vacia antes de tiempo corta con el aviso, sin pedir para siempre', async () => {
    const { pedidos, traer } = api(filas(450), (r, pedido) => (pedido > 1 ? { ...r, matches: [] } : r))
    await expect(traer()).rejects.toThrow(CAMBIO)
    expect(pedidos).toHaveLength(2)
  })

  it('si un pedido falla, falla con ese motivo', async () => {
    const { traer } = api(filas(450), (r, pedido) => {
      if (pedido === 2) throw new Error('500 Internal Server Error en /matches/')
      return r
    })
    await expect(traer()).rejects.toThrow('500 Internal Server Error en /matches/')
  })

  it('con 120 partidas el CSV trae las 120 y la cabecera', async () => {
    const { traer } = api(filas(120))
    const lineas = csvText([{ key: 'id', label: 'Partida' }, { key: 'map', label: 'Mapa' }], await traer()).split('\r\n')
    expect(lineas).toHaveLength(121)
    expect(lineas[0]).toBe('Partida;Mapa')
    expect(lineas[1]).toBe('120;Mapa 120')
    expect(lineas[120]).toBe('1;Mapa 1')
  })
})
