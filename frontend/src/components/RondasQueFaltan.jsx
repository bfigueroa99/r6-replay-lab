import React from 'react'
import { Link } from 'react-router-dom'

import { useApi } from '../api.js'
import { resumenFaltantes, textoFaltantes } from '../rondasQueFaltan.js'
import { DataTable, Panel, ResultChip } from './ui.jsx'

const COLUMNAS = [
  {
    key: 'played_at',
    label: 'Cuándo',
    render: (row) => <Link to={`/partidas/${row.id}`}>{row.played_at.slice(0, 16).replace('T', ' ')}</Link>,
  },
  {
    key: 'map',
    label: 'Mapa',
    left: true,
    render: (row) => (
      <>
        {row.map}
        {row.excluded ? (
          <>
            {' '}
            <span className="chip" title="No cuenta en tus números">
              excluida
            </span>
          </>
        ) : null}
      </>
    ),
  },
  { key: 'score', label: 'Marcador', sortable: false },
  {
    key: 'result',
    label: 'Resultado',
    render: (row) => <ResultChip won={row.won}>{row.result}</ResultChip>,
  },
  { key: 'rounds', label: 'Rondas', help: 'Las que están importadas.' },
  {
    key: 'falta',
    label: 'Qué falta',
    left: true,
    wrap: true,
    sortable: false,
    render: textoFaltantes,
    csv: textoFaltantes,
  },
  { key: 'folder', label: 'Carpeta', left: true, dim: true, wrap: true },
]

/** Panel aparte, con su propia consulta: si falla, el resto de Datos sigue. */
export default function RondasQueFaltan() {
  const { data, error } = useApi('/import/missing-rounds/')
  const filas = data?.matches

  let cuerpo
  if (error) cuerpo = <p className="note">No se pudo leer qué rondas faltan: {error}</p>
  else if (!filas) cuerpo = <p className="note">Cargando…</p>
  else if (!filas.length) cuerpo = <p className="note">No falta ninguna ronda en tus partidas.</p>
  else {
    cuerpo = (
      <>
        <p className="note" style={{ marginTop: 0 }}>
          {resumenFaltantes(filas)}. No entran en Remontadas y derrumbes; si puede faltar el
          final, tampoco en Partidas ganadas. Sus rondas sí cuentan en el resto, salvo las excluidas.
        </p>
        <DataTable
          columns={COLUMNAS}
          rows={filas}
          initialSort={{ key: 'played_at', dir: 'desc' }}
          rowKey={(row) => row.id}
          csvName="rondas-que-faltan"
        />
        <p className="note">
          Si el archivo aparece, ponlo en su carpeta y corre{' '}
          <code>python manage.py import_replays &quot;ruta de la carpeta&quot;</code> desde{' '}
          <code>backend</code>. «Importar replays» se salta las carpetas ya importadas.
        </p>
      </>
    )
  }

  return (
    <Panel
      id="rondas-que-faltan"
      title="Rondas que faltan"
      hint="Partidas sin el .rec de alguna ronda. El replay no distingue un final perdido de una rendición: ese caso es solo una sospecha."
    >
      {cuerpo}
    </Panel>
  )
}
