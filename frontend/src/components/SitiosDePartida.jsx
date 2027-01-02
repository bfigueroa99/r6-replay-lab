import React from 'react'

import { filasSitios, hayPocas, haySinHistorial } from '../sitiosDePartida.js'
import { DataTable, Panel, SideChip } from './ui.jsx'

/** Los sitios que toco en la partida, con lo de siempre al lado. Sin color: son una a tres rondas por fila. */
export default function SitiosDePartida({ sites, mapa }) {
  const filas = filasSitios(sites)
  if (!filas.length) return null
  const minimo = sites.min_rounds
  return (
    <Panel
      title="Sitios de esta partida"
      hint={`Cuántas ganaste en cada sitio y, al lado, tu winrate de siempre ahí en ${mapa}, sin contar esta partida.`}
    >
      <DataTable
        columns={[
          { key: 'site', label: 'Sitio', left: true, wrap: true, sortable: false },
          {
            key: 'side',
            label: 'Lado',
            left: true,
            sortable: false,
            render: (row) => <SideChip side={row.side} />,
          },
          { key: 'rounds', label: 'Rondas', sortable: false },
          { key: 'won', label: 'Ganadas', sortable: false },
          { key: 'lost', label: 'Perdidas', sortable: false },
          {
            key: 'historial',
            label: 'De siempre',
            sortable: false,
            help: `Tu winrate en ese sitio y lado, y de cuántas rondas con ganador sale. Un * marca menos de ${minimo} rondas jugadas.`,
          },
        ]}
        rows={filas}
        initialSort={{ key: 'orden', dir: 'asc' }}
        rowKey={(row) => row.clave}
      />
      {hayPocas(filas) ? (
        <p className="note">* menos de {minimo} rondas jugadas: el winrate puede ser varianza.</p>
      ) : null}
      {haySinHistorial(filas) ? (
        <p className="note">— es la primera vez que juegas ese sitio de ese lado, sin contar las excluidas.</p>
      ) : null}
    </Panel>
  )
}
