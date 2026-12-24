import React from 'react'

import { filasAQuienVengas, hayPocas } from '../aQuienVengas.js'
import { DataTable, Panel, SideChip, pct } from './ui.jsx'

function tasa(key, label, help, minimo) {
  return {
    key,
    label,
    help: `${help} Un * marca menos de ${minimo} oportunidades.`,
    render: (row) => (
      <>
        {pct(row[key])}
        {row.low ? (
          <span className="dim muestra-chica" title={`Menos de ${minimo} oportunidades`}>
            *
          </span>
        ) : null}
      </>
    ),
  }
}

/** Panel aparte, sin consulta propia: Compañeros ya trae `avenge_chances`. */
export default function AQuienVengas({ datos }) {
  const filas = filasAQuienVengas(datos)
  const minimo = datos?.min_chances

  return (
    <Panel
      title="A cuántos vengas"
      hint="Cada vez que un rival mata a un compañero contigo vivo: si lo vengaste tú, otro o nadie, dentro de la ventana de trade. El replay no trae posiciones: no vengar puede ser que estabas lejos."
    >
      <DataTable
        columns={[
          {
            key: 'side',
            label: 'Lado',
            left: true,
            render: (row) => (row.side === 'total' ? row.etiqueta : <SideChip side={row.side} />),
            csv: (row) => row.etiqueta,
          },
          { key: 'chances', label: 'Oportunidades', help: 'Compañeros que un rival mató mientras seguías vivo.' },
          { key: 'by_me', label: 'La vengaste tú' },
          tasa('by_me_pct', '% tú', 'De todas las oportunidades, cuántas vengaste tú.', minimo),
          { key: 'by_other', label: 'La vengó otro' },
          { key: 'nobody', label: 'Nadie' },
          tasa('nobody_pct', '% nadie', 'De todas las oportunidades, cuántas quedaron sin vengar.', minimo),
        ]}
        rows={filas}
        initialSort={{ key: 'orden', dir: 'asc' }}
        rowKey={(row) => row.side}
        csvName="a-cuantos-vengas"
        empty="Ningún compañero cayó ante un rival contigo vivo con estos filtros."
      />
      {hayPocas(filas) ? <p className="note">* menos de {minimo} oportunidades: puede ser varianza.</p> : null}
    </Panel>
  )
}
