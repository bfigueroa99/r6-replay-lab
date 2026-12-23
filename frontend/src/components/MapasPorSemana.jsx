import React from 'react'

import { useApi } from '../api.js'
import { columnasDeSemana, filasMapasPorSemana, hayHuecos } from '../mapasPorSemana.js'
import { MUESTRA_PARTIDAS } from '../margen.js'
import { DataTable, ErrorBox, Loading, Panel, pct } from './ui.jsx'

const ATENUADO = { color: 'var(--muted)' }

const COLUMNAS_RESULTADO = [
  {
    key: 'decided',
    label: 'Con resultado',
    help: 'Partidas ganadas o perdidas. Un empate o una incompleta no entra al winrate.',
  },
  {
    key: 'winrate',
    label: 'Winrate',
    help: `Partidas ganadas sobre las que tienen resultado, en todas estas semanas. Un * marca menos de ${MUESTRA_PARTIDAS}.`,
    render: (row) =>
      row.poca ? (
        <span style={ATENUADO}>
          {pct(row.winrate)}
          <span title={`Menos de ${MUESTRA_PARTIDAS} partidas con resultado`}>*</span>
        </span>
      ) : (
        pct(row.winrate)
      ),
  },
]

/** El cero va atenuado: asi se ve de un vistazo donde se corta un mapa. */
const conteo = (key) => (row) => (row[key] === 0 ? <span style={ATENUADO}>0</span> : row[key])

/** Panel aparte, con su propia consulta, para que Tendencias sume un import y una linea. */
export default function MapasPorSemana({ filters }) {
  const { data, error, loading } = useApi('/maps/weekly/', filters)

  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else {
    const filas = filasMapasPorSemana(data)
    cuerpo = (
      <>
        <DataTable
          columns={[
            { key: 'map', label: 'Mapa', left: true },
            { key: 'matches', label: 'Partidas' },
            ...columnasDeSemana(data?.weeks).map((col) => ({ ...col, render: conteo(col.key) })),
            ...COLUMNAS_RESULTADO,
          ]}
          rows={filas}
          initialSort={{ key: 'matches', dir: 'desc' }}
          rowKey={(row) => row.clave}
          csvName="mapas-por-semana"
          empty="No hay partidas con estos filtros."
        />
        {filas.some((fila) => fila.poca) ? (
          <p className="note">
            * menos de {MUESTRA_PARTIDAS} partidas con resultado: el winrate puede ser varianza.
          </p>
        ) : null}
        {hayHuecos(data?.weeks) ? (
          <p className="note">Entre estas columnas hay semanas sin partidas con estos filtros.</p>
        ) : null}
      </>
    )
  }

  return (
    <Panel
      title="Qué mapas te tocan"
      hint="Tus partidas en cada mapa, semana a semana, en las últimas 8 semanas que tienen partidas con estos filtros. Cada columna es una semana y lleva la fecha de su lunes. El lado, el operador y el sitio no cambian esta tabla: una partida tiene los dos lados."
    >
      {cuerpo}
    </Panel>
  )
}
