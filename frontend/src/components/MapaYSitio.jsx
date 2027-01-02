import React from 'react'

import { useApi } from '../api.js'
import { filasMapaYSitio, hayMuestraChica } from '../mapaYSitio.js'
import { ETIQUETAS_LADO } from '../perdidasVivo.js'
import { DataTable, ErrorBox, Loading, Panel, SideChip, pct } from './ui.jsx'

/** Panel aparte, con su propia consulta, para que Tendencias sume un import y una linea. */
export default function MapaYSitio({ filters }) {
  const { data, error, loading } = useApi('/rounds/by-site/', filters)

  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else {
    const filas = filasMapaYSitio(data)
    const minimo = data?.min_rounds
    cuerpo = (
      <>
        <DataTable
          columns={[
            { key: 'map', label: 'Mapa', left: true },
            { key: 'site', label: 'Sitio', left: true, wrap: true },
            {
              key: 'side',
              label: 'Lado',
              left: true,
              render: (row) => <SideChip side={row.side} />,
              csv: (row) => ETIQUETAS_LADO[row.side] ?? row.side,
            },
            { key: 'rounds', label: 'Rondas' },
            { key: 'rounds_won', label: 'Ganadas' },
            { key: 'rounds_lost', label: 'Perdidas' },
            {
              key: 'winrate',
              label: 'Winrate',
              help: `Ganadas sobre rondas con ganador. Un * marca menos de ${minimo} rondas.`,
              render: (row) =>
                row.low_sample ? (
                  <span style={{ color: 'var(--muted)' }}>
                    {pct(row.winrate)}
                    <span title={`Menos de ${minimo} rondas`}>*</span>
                  </span>
                ) : (
                  pct(row.winrate)
                ),
            },
          ]}
          rows={filas}
          initialSort={{ key: 'rounds', dir: 'desc' }}
          rowKey={(row) => row.clave}
          csvName="por-mapa-y-sitio"
          empty="Ninguna ronda con sitio conocido con estos filtros."
        />
        {hayMuestraChica(filas) ? (
          <p className="note">* menos de {minimo} rondas: el winrate puede ser varianza.</p>
        ) : null}
      </>
    )
  }

  return (
    <Panel
      title="Por mapa y sitio"
      hint="Tus rondas en cada sitio, por lado. Compara un sitio con otros del mismo lado: atacar y defender parten de winrates distintos. Una ronda sin ganador cuenta en Rondas y no en Ganadas ni en Perdidas."
    >
      {cuerpo}
    </Panel>
  )
}
