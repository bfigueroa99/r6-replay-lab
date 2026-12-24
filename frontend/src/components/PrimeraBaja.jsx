import React from 'react'

import { useApi } from '../api.js'
import { ETIQUETAS_LADO } from '../perdidasVivo.js'
import { filasPrimeraBaja, hayPocas, textoAparte } from '../primeraBaja.js'
import { DataTable, ErrorBox, Loading, Panel, SideChip, pct } from './ui.jsx'

function columnas(minimo, conMapa) {
  const winrate = (grupo, label, help) => ({
    key: `${grupo}_winrate`,
    label,
    help: `${help} Un * marca menos de ${minimo} de esas rondas.`,
    render: (row) =>
      row[`${grupo}_low`] ? (
        <span style={{ color: 'var(--muted)' }}>
          {pct(row[`${grupo}_winrate`])}
          <span title={`Menos de ${minimo} rondas`}>*</span>
        </span>
      ) : (
        pct(row[`${grupo}_winrate`])
      ),
  })
  return [
    ...(conMapa ? [{ key: 'map', label: 'Mapa', left: true }] : []),
    {
      key: 'side',
      label: 'Lado',
      left: true,
      render: (row) => <SideChip side={row.side} />,
      csv: (row) => ETIQUETAS_LADO[row.side] ?? row.side,
    },
    { key: 'rounds', label: 'Rondas' },
    { key: 'team_rounds', label: 'Abre tu equipo', help: 'Rondas en que la primera baja fue tuya o de un compañero.' },
    winrate('team', 'Ganas si abre tu equipo', 'De las que abre tu equipo, cuántas ganaron.'),
    { key: 'rival_rounds', label: 'Abre el rival', help: 'Rondas en que la primera baja fue del otro equipo.' },
    winrate('rival', 'Ganas si abre el rival', 'De las que abre el rival, cuántas ganaron igual.'),
  ]
}

/** Panel aparte, con su propia consulta, para que Tendencias sume un import y una linea. */
export default function PrimeraBaja({ filters }) {
  const { data, error, loading } = useApi('/rounds/first-kill/', filters)

  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else {
    const lados = filasPrimeraBaja(data?.sides)
    const mapas = filasPrimeraBaja(data?.maps)
    const minimo = data?.min_rounds
    const aparte = textoAparte(data?.apart)
    cuerpo = (
      <>
        {mapas.length ? (
          <>
            <DataTable
              columns={columnas(minimo, false)}
              rows={lados}
              initialSort={{ key: 'orden', dir: 'asc' }}
              rowKey={(row) => row.clave}
              csvName="primera-baja"
            />
            <h3 style={{ margin: '16px 0 8px' }}>Por mapa</h3>
            <DataTable
              columns={columnas(minimo, true)}
              rows={mapas}
              initialSort={{ key: 'orden', dir: 'asc' }}
              rowKey={(row) => row.clave}
              csvName="primera-baja-mapas"
            />
          </>
        ) : (
          <p className="note">Ninguna ronda con una primera baja entre rivales con estos filtros.</p>
        )}
        {hayPocas([...lados, ...mapas]) ? (
          <p className="note">* menos de {minimo} rondas: el winrate puede ser varianza.</p>
        ) : null}
        {aparte ? <p className="note">{aparte}</p> : null}
      </>
    )
  }

  return (
    <Panel
      title="Qué hace tu equipo con la primera baja"
      hint="Tu winrate de ronda según qué equipo saca la primera baja, seas tú o un compañero. Quien abre suele ganar la ronda: compara un mapa con otro del mismo lado, no con el 50 %."
    >
      {cuerpo}
    </Panel>
  )
}
