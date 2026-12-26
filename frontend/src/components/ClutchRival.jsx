import React from 'react'
import { Link } from 'react-router-dom'

import { useApi } from '../api.js'
import { filasPorTramo, filasRivales, hayPocas, notaUnSoloIntento } from '../clutchRival.js'
import { DataTable, ErrorBox, Loading, Panel, pct } from './ui.jsx'

/** Las tres columnas de numeros, iguales en las dos tablas. */
function columnasDeConteo(minimo) {
  return [
    { key: 'attempts', label: 'Intentos', help: 'Rondas en que quedó solo contra tu equipo.' },
    { key: 'escaped', label: 'Se te escaparon', help: 'De esas, las que ganó igual su equipo.' },
    {
      key: 'pct',
      label: '% escapadas',
      help: `Se te escaparon sobre intentos. Un * marca menos de ${minimo} intentos.`,
      render: (row) => (
        <>
          {pct(row.pct)}
          {row.low_sample ? (
            <span className="dim muestra-chica" title={`Menos de ${minimo} intentos`}>
              *
            </span>
          ) : null}
        </>
      ),
    },
  ]
}

/** Panel aparte, con su propia consulta, como `CierreDeRonda`. */
export default function ClutchRival({ filters }) {
  const { data, error, loading } = useApi('/duels/rival-clutches/', filters)
  const tramos = filasPorTramo(data)

  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else if (!tramos.length) {
    cuerpo = <p className="note">Ningún rival quedó solo contra tu equipo con estos filtros.</p>
  } else {
    const rivales = filasRivales(data)
    const unSoloIntento = notaUnSoloIntento(data.single_attempt, rivales.length)
    const conteo = columnasDeConteo(data.min_attempts)
    cuerpo = (
      <>
        <DataTable
          columns={[{ key: 'label', label: 'Situación', left: true, sortable: false }, ...conteo]}
          rows={tramos}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(row) => row.clave}
          csvName="clutch-rival"
        />
        {rivales.length ? (
          <>
            <h3 style={{ margin: '16px 0 8px' }}>Por rival</h3>
            <DataTable
              columns={[
                {
                  key: 'username',
                  label: 'Rival',
                  left: true,
                  render: (row) => <Link to={`/jugadores/${row.player_id}`}>{row.username}</Link>,
                },
                ...conteo,
              ]}
              rows={rivales}
              initialSort={{ key: 'orden', dir: 'asc' }}
              rowKey={(row) => row.player_id}
              csvName="clutch-rival-jugadores"
            />
          </>
        ) : null}
        {unSoloIntento ? <p className="note">{unSoloIntento}</p> : null}
        {hayPocas(tramos, rivales) ? (
          <p className="note">* menos de {data.min_attempts} intentos: puede ser varianza.</p>
        ) : null}
      </>
    )
  }

  return (
    <Panel
      title="Rivales que te ganan el 1vX"
      hint="Rondas en que un rival quedó solo contra tu equipo, y cuántas ganó igual. 1v2: quedaba solo contra dos de ustedes."
    >
      {cuerpo}
    </Panel>
  )
}
