/**
 * Recorrer una tras otra las rondas que encontro el buscador (ficha 168), sin
 * React. La busqueda viaja en la query del detalle:
 * `/partidas/27?rondas=apertura-perdida&lugar=2&side=Defense#ronda-4`.
 */

import { RESULTADOS, TIPOS, rutaDeTipo } from './buscadorRondas.js'
import { conFiltros, filtrosDeUrl, queryDeFiltros } from './filtrosUrl.js'
import { anclaDeRonda } from './navegacionRondas.js'

/** El valor de `rondas` sin tipo elegido: vacio se confundiria con no traer busqueda. */
const TODAS = 'todas'

/**
 * Rondas que se piden a cada lado. Con mas de una, la lista se puede correr (una
 * partida excluida o importada entre medio) sin perder la ronda.
 */
const MARGEN = 15

/** El detalle parado en esa ronda, con la busqueda y su lugar (desde 1) en la lista. */
export function enlaceDeRecorrido(ronda, busqueda, lugar) {
  const params = new URLSearchParams({ rondas: busqueda.tipo || TODAS, lugar: String(lugar) })
  if (busqueda.resultado) params.set('resultado', busqueda.resultado)
  const filtros = queryDeFiltros(busqueda.filtros)
  return `/partidas/${ronda.match_id}?${params}${filtros ? `&${filtros}` : ''}${anclaDeRonda(ronda.number)}`
}

/** `{ tipo, resultado, filtros, lugar }`, o `null` si la query no trae una busqueda valida. */
export function busquedaDeUrl(search) {
  const params = new URLSearchParams(search || '')
  const rondas = params.get('rondas')
  const lugar = params.get('lugar')
  if (rondas !== TODAS && !TIPOS.some((tipo) => tipo.value === rondas)) return null
  // hasta seis cifras: el backend tampoco pasa de ese offset
  if (!/^[1-9]\d{0,5}$/.test(lugar || '')) return null
  const resultado = params.get('resultado') || ''
  return {
    tipo: rondas === TODAS ? '' : rondas,
    resultado: RESULTADOS.some((r) => r.value === resultado) ? resultado : '',
    filtros: filtrosDeUrl(params),
    lugar: Number(lugar),
  }
}

/** Un solo pedido a `/rounds/` alcanza para la ronda, sus vecinas y la cuenta. */
export function paramsDelTramo({ tipo, resultado, filtros, lugar }) {
  return {
    ...filtros,
    kind: tipo,
    result: resultado,
    limit: 2 * MARGEN + 1,
    offset: Math.max(0, lugar - 1 - MARGEN),
  }
}

/**
 * Donde esta la ronda del ancla dentro del tramo, o `null`. Se busca por
 * partida y numero y no por el lugar de la URL, que queda viejo si la lista se
 * corrio. El lugar sale del `offset` de la respuesta y no del pedido: mientras
 * llega la nueva, el de la anterior sigue siendo cierto.
 */
export function ubicar(data, matchId, hash, busqueda) {
  const rondas = data?.rounds ?? []
  const i = rondas.findIndex((r) => String(r.match_id) === String(matchId) && anclaDeRonda(r.number) === hash)
  if (i === -1) return null
  const lugar = data.offset + i + 1
  const enlace = (vecina, suLugar) => (vecina ? enlaceDeRecorrido(vecina, busqueda, suLugar) : null)
  return {
    lugar,
    total: data.total,
    ronda: rondas[i].number + 1,
    anterior: enlace(rondas[i - 1], lugar - 1),
    siguiente: enlace(rondas[i + 1], lugar + 1),
  }
}

/** `to` y `state` para volver al buscador en la pagina que tiene ese lugar. */
export function vueltaALaLista({ tipo, resultado, filtros }, lugar, porPagina) {
  return {
    to: conFiltros(rutaDeTipo(tipo), filtros),
    // `filtrosExactos`: sin query, App pondria los filtros de otra pagina
    state: { resultado, offset: Math.floor((lugar - 1) / porPagina) * porPagina, filtrosExactos: true },
  }
}
