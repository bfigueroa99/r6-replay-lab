import React from 'react'

import { useApi } from '../api.js'
import { filasDeCierre, hayCierres, textoCelda } from '../cierreDeRonda.js'
import { MUESTRA_CORTE } from '../muestra.js'
import { DataTable, ErrorBox, Loading, Panel } from './ui.jsx'

const COLUMNAS = [
  { key: 'label', label: 'Lado', left: true, sortable: false },
  {
    key: 'closed_pct',
    label: 'Ganadas: la cerraste',
    help: 'Rondas ganadas por eliminación en que la última baja fue tuya.',
    render: (row) => textoCelda(row.closed, row.won_rounds, row.closed_pct),
  },
  {
    key: 'last_to_fall_pct',
    label: 'Perdidas: caíste último',
    help: 'Rondas perdidas por eliminación en que fuiste la última baja de tu equipo.',
    render: (row) => textoCelda(row.last_to_fall, row.lost_rounds, row.last_to_fall_pct),
  },
]

/**
 * Panel aparte, con su propia consulta, para que Duelos sume un import y una
 * linea, como `EstadoAlMatar` (la 147 toca otro panel de esa pagina).
 */
export default function CierreDeRonda({ filters }) {
  const { data, error, loading } = useApi('/duels/closing/', filters)

  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else if (!hayCierres(data)) {
    cuerpo = (
      <p className="note">
        Con estos filtros no hay rondas ganadas o perdidas por eliminación con su última baja en el feed.
      </p>
    )
  } else {
    const filas = filasDeCierre(data)
    cuerpo = (
      <>
        <DataTable
          columns={COLUMNAS}
          rows={filas}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(row) => row.side}
          csvName="quien-cierra-la-ronda"
        />
        {filas.some((fila) => fila.poca) ? (
          <p className="note">
            Ojo: alguna fila tiene menos de {MUESTRA_CORTE} rondas; la diferencia puede ser varianza.
          </p>
        ) : null}
        {data.unknown ? (
          <p className="note">
            {data.unknown} {data.unknown === 1 ? 'ronda' : 'rondas'} por eliminación no entran: su última baja no se
            puede atribuir (teamkill, muerte sin autor, abandono o sin feed).
          </p>
        ) : null}
      </>
    )
  }

  return (
    <Panel
      title="Quién cierra la ronda"
      hint="En las rondas que terminan por eliminación, si la última baja fue tuya cuando ganan y si fuiste el último de tu equipo en caer cuando pierden. Separa al que remata del que abre, que es lo que mide Duelos de apertura."
    >
      {cuerpo}
    </Panel>
  )
}
