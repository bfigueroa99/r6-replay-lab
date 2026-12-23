import { useCallback, useEffect, useState } from 'react'

const BASE = '/api'

export function qs(params = {}) {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value === '' || value === null || value === undefined || value === false) return
    search.set(key, value === true ? '1' : value)
  })
  const text = search.toString()
  return text ? `?${text}` : ''
}

export async function get(path, params) {
  const response = await fetch(`${BASE}${path}${qs(params)}`)
  if (!response.ok) {
    // el status viaja aparte para que la pagina distinga "no existe" (404) de
    // la API caida, que llega como TypeError del fetch y sin status
    const error = new Error(`${response.status} ${response.statusText} en ${path}`)
    error.status = response.status
    throw error
  }
  return response.json()
}

// Siempre JSON, aunque no haya nada que mandar: el backend rechaza con 415 los
// POST sin application/json para que un formulario de otra pagina no pueda
// dispararlos.
export async function post(path, params, body = {}) {
  const options = {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }
  const response = await fetch(`${BASE}${path}${qs(params)}`, options)
  if (!response.ok) {
    // el backend manda {"error": "..."} en los 400; es mas util que el status
    let detail = `${response.status} ${response.statusText} en ${path}`
    try {
      const data = await response.json()
      if (data?.error) detail = data.error
    } catch {
      /* la respuesta no traia JSON */
    }
    throw new Error(detail)
  }
  return response.json()
}

/** Hook de lectura: devuelve { data, error, status, loading, reload }. */
export function useApi(path, params, deps = []) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(true)
  const [nonce, setNonce] = useState(0)
  // a que peticion responde lo que hay en `data` o en `error`
  const [atendida, setAtendida] = useState(null)

  const serialized = qs(params)
  const pedida = `${path}${serialized}`

  useEffect(() => {
    // una bandera por request y no una compartida: con una sola, al cambiar
    // rapido de filtro la respuesta vieja que llega tarde ve la bandera ya
    // prendida por la request nueva y pisa sus datos
    let vigente = true
    setLoading(true)
    // un 404 del path anterior haria que la pagina diga "no existe" mientras
    // carga el nuevo
    setStatus(null)
    get(path, params)
      .then((payload) => {
        if (vigente) {
          setData(payload)
          setError(null)
          setStatus(null)
        }
      })
      .catch((err) => {
        if (vigente) {
          setError(err.message)
          setStatus(err.status ?? null)
        }
      })
      .finally(() => {
        if (!vigente) return
        setAtendida(pedida)
        setLoading(false)
      })
    return () => {
      vigente = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, serialized, nonce, ...deps])

  const reload = useCallback(() => setNonce((n) => n + 1), [])
  // el efecto prende `loading` recien despues del primer render con los
  // parametros nuevos: en ese render la pagina veria la respuesta anterior como
  // definitiva y, con 0 rondas y sin filtros, desmontaria la barra y soltaria el foco
  return { data, error, status, loading: loading || atendida !== pedida, reload }
}
