import React, { useState } from 'react'
import { Link, useLocation, useNavigate, useNavigationType, useParams } from 'react-router-dom'

import { get, useApi } from '../api.js'
import Filters from '../components/Filters.jsx'
import { DataTable, EmptyState, ErrorBox, Loading, Panel, ResultChip, SideChip } from '../components/ui.jsx'
import {
  POR_PAGINA,
  RESULTADOS,
  TIPOS,
  claveDeBusqueda,
  filasDeRondas,
  resumen,
  rutaDeTipo,
  tipoDeRuta,
} from '../buscadorRondas.js'
import { conFiltros, filtrosDeUrl } from '../filtrosUrl.js'
import { offsetVigente } from '../partidas.js'
import { ETIQUETAS_LADO } from '../perdidasVivo.js'
import { enlaceDeRecorrido } from '../recorridoRondas.js'
import { hayFiltros } from '../tipoPartida.js'
import { traerTodo } from '../traerTodo.js'

const COLUMNAS = [
  {
    key: 'fecha',
    label: 'Cuándo',
    left: true,
    sortable: false,
    // el nombre empieza por lo que se ve: quien dicta a la voz dice eso (WCAG 2.5.3)
    render: (row) => (
      <Link to={row.enlace} aria-label={`${row.fecha}: ronda ${row.ronda} en ${row.map}`}>
        {row.fecha}
      </Link>
    ),
  },
  { key: 'map', label: 'Mapa', left: true, sortable: false },
  { key: 'ronda', label: 'Ronda', sortable: false },
  {
    key: 'side',
    label: 'Lado',
    left: true,
    sortable: false,
    render: (row) => <SideChip side={row.side} />,
    csv: (row) => ETIQUETAS_LADO[row.side] ?? row.side,
  },
  { key: 'site', label: 'Sitio', left: true, sortable: false, dim: true },
  { key: 'operator', label: 'Operador', left: true, sortable: false },
  { key: 'kills', label: 'Bajas', sortable: false },
  { key: 'muerte', label: 'Moriste', sortable: false },
  {
    key: 'resultado',
    label: 'Resultado',
    sortable: false,
    render: (row) => <ResultChip won={row.won}>{row.resultado}</ResultChip>,
  },
]

export default function Rondas({ filters, setFilters, runImport, importing }) {
  const navigate = useNavigate()
  // el tipo vive en la ruta y no en la query: App reescribe la query con las
  // claves de los filtros globales y borraria la suya
  const tipo = tipoDeRuta(useParams().tipo)
  // "Volver a la lista" del detalle trae el resultado y la pagina de donde se
  // salio. Con PUSH y nada mas: recargar o Atras empiezan de cero, como siempre
  const { search, state } = useLocation()
  const vuelta = useNavigationType() === 'PUSH' && state?.filtrosExactos ? state : null
  const [resultado, setResultado] = useState(vuelta?.resultado ?? '')
  const clave = claveDeBusqueda(filters, tipo, resultado)
  // la clave inicial sale de la URL y no de `filters`: si se recargo el detalle,
  // App todavia no la leyo en este render y la pagina guardada se perderia
  const [pagina, setPagina] = useState(() => ({
    clave: claveDeBusqueda(filtrosDeUrl(search), tipo, resultado),
    offset: vuelta?.offset ?? 0,
  }))
  const offset = offsetVigente(pagina, clave)
  const params = (desde, limite) => ({ ...filters, kind: tipo, result: resultado, limit: limite, offset: desde })
  const { data, error, loading } = useApi('/rounds/', params(offset, POR_PAGINA))

  // replace, como los selects de la barra: Atras vuelve a la pagina de antes y
  // no a la eleccion anterior
  const irATipo = (nuevo, filtros) => navigate(conFiltros(rutaDeTipo(nuevo), filtros), { replace: true })

  const cambiarFiltros = (nuevos) => {
    setFilters(nuevos)
    // "Limpiar" manda {}: tambien borra el tipo y el resultado, que son de esta pagina
    if (Object.keys(nuevos).length === 0) {
      setResultado('')
      irATipo('', nuevos)
    }
  }

  if (error) return <ErrorBox error={error} />
  if (loading && !data) return <Loading />

  const filtrado = hayFiltros(filters) || Boolean(tipo || resultado)
  // con `loading` la respuesta en pantalla puede ser la de antes de Limpiar
  if (!data?.total && !filtrado && !loading) return <EmptyState onImport={runImport} importing={importing} />

  const total = data?.total || 0
  const busqueda = { tipo, resultado, filtros: filters }
  const filas = filasDeRondas(data?.rounds).map((fila) => ({
    ...fila,
    enlace: enlaceDeRecorrido(fila, busqueda, data.offset + fila.orden + 1),
  }))
  // las paginas se juntan antes de `filasDeRondas`: su `orden` arranca en 0 en
  // cada llamada y, de a una, las mezclaria
  const todasLasFilas = async () =>
    filasDeRondas(
      await traerTodo((desde, limite) => get('/rounds/', params(desde, limite)), {
        lista: 'rounds',
        clave: (ronda) => `${ronda.match_id}-${ronda.number}`,
      }),
    )

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Rondas</h1>
          {/* vacio mientras carga: la cuenta de la busqueda anterior con el tipo
              nuevo diria algo falso, y el lector de pantalla la anunciaria */}
          <p role="status">{loading ? '\u00a0' : resumen(data, tipo, resultado)}</p>
        </div>
      </div>

      <Filters value={filters} onChange={cambiarFiltros} showSite showSession hayExtra={Boolean(tipo || resultado)}>
        <label>
          Tipo de ronda
          <select value={tipo} onChange={(event) => irATipo(event.target.value, filters)}>
            <option value="">Todas</option>
            {TIPOS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
        <label>
          Resultado
          <select value={resultado} onChange={(event) => setResultado(event.target.value)}>
            {RESULTADOS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </label>
      </Filters>

      {total ? (
        <Panel hint="De la más nueva a la más vieja. La fecha abre la partida en esa ronda.">
          <DataTable
            columns={COLUMNAS}
            rows={filas}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => row.clave}
            csvName="rondas"
            csvTodas={total > POR_PAGINA ? todasLasFilas : undefined}
          />

          {total > POR_PAGINA ? (
            <div style={{ display: 'flex', gap: 8, marginTop: 12, alignItems: 'center' }}>
              <button
                className="btn small"
                disabled={offset === 0}
                onClick={() => setPagina({ clave, offset: Math.max(0, offset - POR_PAGINA) })}
              >
                Anteriores
              </button>
              <button
                className="btn small"
                disabled={offset + POR_PAGINA >= total}
                onClick={() => setPagina({ clave, offset: offset + POR_PAGINA })}
              >
                Siguientes
              </button>
              <span className="note">
                {offset + 1}–{Math.min(offset + POR_PAGINA, total)} de {total}
              </span>
            </div>
          ) : null}
        </Panel>
      ) : (
        <p className="note">Ninguna ronda con estos filtros. Cambia alguno o usa Limpiar.</p>
      )}
    </>
  )
}
