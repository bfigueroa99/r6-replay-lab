import React, { useEffect, useRef } from 'react'
import { Link, useLocation, useNavigationType } from 'react-router-dom'

import { useApi } from '../api.js'
import { POR_PAGINA, TIPOS } from '../buscadorRondas.js'
import { busquedaDeUrl, paramsDelTramo, ubicar, vueltaALaLista } from '../recorridoRondas.js'

/** Anterior y siguiente de la lista de Rondas, en el detalle abierto desde ahi (ficha 168). */
export default function BarraRecorrido({ matchId }) {
  const busqueda = busquedaDeUrl(useLocation().search)
  // aparte de la barra: por cualquier otro camino no se pide nada a la API
  return busqueda ? <Barra matchId={matchId} busqueda={busqueda} /> : null
}

function Barra({ matchId, busqueda }) {
  const { hash, key, state } = useLocation()
  const navegacion = useNavigationType()
  const { data, error, loading } = useApi('/rounds/', paramsDelTramo(busqueda))
  const lugar = ubicar(data, matchId, hash, busqueda)
  const vuelta = vueltaALaLista(busqueda, lugar?.lugar ?? busqueda.lugar, POR_PAGINA)

  const texto = useRef(null)
  const anterior = useRef(null)
  const siguiente = useRef(null)
  const atendida = useRef(null)
  const ubicada = Boolean(lugar)

  // Al pasar a otra partida el detalle se vuelve a montar y el enlace enfocado
  // desaparece: sin esto el foco cae al body en cada paso. Recargar o Atras
  // (POP) no lo mueven, y cada navegacion se atiende una sola vez.
  useEffect(() => {
    if (!ubicada || navegacion === 'POP' || !state?.paso || atendida.current === key) return
    atendida.current = key
    const enlace = state.paso === 'anterior' ? anterior.current : siguiente.current
    // en la primera y en la ultima ese enlace no esta: el texto dice donde quedaste
    const destino = enlace ?? texto.current
    destino?.focus({ preventScroll: true })
  }, [ubicada, navegacion, state, key])

  const nombre = TIPOS.find((t) => t.value === busqueda.tipo)?.label ?? 'Todas tus rondas'
  let mensaje = nombre
  if (lugar) mensaje = `${nombre} · ${lugar.lugar} de ${lugar.total}: R${lugar.ronda}`
  else if (error) mensaje = 'No se pudo cargar la lista.'
  else if (!loading) mensaje = 'Esta ronda ya no está en la lista.'

  const paso = (cual, ref, etiqueta) =>
    lugar?.[cual] ? (
      <Link
        ref={ref}
        className="btn small"
        to={lugar[cual]}
        state={{ paso: cual }}
        aria-describedby="recorrido-lugar"
      >
        {etiqueta}
      </Link>
    ) : null

  return (
    <nav className="recorrido" aria-label="Rondas encontradas">
      {/* tabIndex -1: en la primera y en la ultima recibe el foco del enlace que ya no esta */}
      <p id="recorrido-lugar" ref={texto} tabIndex={-1}>
        {mensaje}
      </p>
      {paso('anterior', anterior, 'Ronda anterior')}
      {paso('siguiente', siguiente, 'Ronda siguiente')}
      <Link className="btn small" to={vuelta.to} state={vuelta.state}>
        Volver a la lista
      </Link>
    </nav>
  )
}
