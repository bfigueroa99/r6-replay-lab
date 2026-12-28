/** Tests de la línea de vivos del detalle de la ronda (ficha 177). */

import { describe, expect, it } from 'vitest'

import casos from './casosLineaDeVivos.json'
import { estadoDe, lineaDeVivos } from './lineaDeVivos.js'

const ronda = ({ jugadores, eventos }) => ({
  players: jugadores.map(([username, team_index]) => ({ username, team_index })),
  events: eventos.map(([kind, actor, target, clock, elapsed], order) => ({ order, kind, actor, target, clock, elapsed })),
})

describe('lineaDeVivos', () => {
  // los mismos casos corren contra `ventaja_maxima` en backend/tests/test_casos_linea_de_vivos.py
  it.each(casos.map((c) => [c.nombre, c]))('%s', (_nombre, caso) => {
    const pasos = lineaDeVivos(ronda(caso), caso.equipo)
    expect(pasos.map((p) => [p.mios, p.suyos, p.segundo])).toEqual(caso.pasos)
  })

  it('sigue el orden del feed y no el del reloj ni el del arreglo', () => {
    const r = ronda(casos[0])
    expect(lineaDeVivos({ ...r, events: [...r.events].reverse() }, 0)).toEqual(lineaDeVivos(r, 0))
  })

  it('sin saber cuál es tu equipo, o con un equipo vacío, no hay tira', () => {
    const r = ronda(casos[0])
    for (const equipo of [-1, undefined, null, 7]) expect(lineaDeVivos(r, equipo)).toEqual([])
    expect(lineaDeVivos({ ...r, players: r.players.filter((p) => p.team_index === 0) }, 0)).toEqual([])
  })

  it('sin jugadores o sin eventos no rompe', () => {
    expect(lineaDeVivos({ events: [] }, 0)).toEqual([])
    expect(lineaDeVivos({ players: ronda(casos[0]).players }, 0)).toEqual([])
    expect(lineaDeVivos(undefined, 0)).toEqual([])
  })
})

describe('estadoDe', () => {
  it('compara los vivos de los dos equipos', () => {
    expect(estadoDe({ mios: 5, suyos: 4 })).toBe('ventaja')
    expect(estadoDe({ mios: 3, suyos: 3 })).toBe('parejo')
    expect(estadoDe({ mios: 1, suyos: 2 })).toBe('desventaja')
  })
})
