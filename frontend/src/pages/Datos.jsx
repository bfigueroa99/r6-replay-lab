import React, { useState } from 'react'
import { Link } from 'react-router-dom'

import { post, useApi } from '../api.js'
import RondasQueFaltan from '../components/RondasQueFaltan.jsx'
import { Aviso, DataTable, ErrorBox, Loading, Panel, SideChip } from '../components/ui.jsx'
import { enlaceRondas, textoFiltros } from '../exportarRondas.js'

const fecha = (iso) => (iso ? iso.slice(0, 10).split('-').reverse().slice(0, 2).join('-') : '—')

/** "1 partida" y no "1 partidas": se ve en cada fila. */
const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`

const VACIAS = { maps: {}, operators: {}, gamemodes: {}, match_types: {} }

const rango = (row) =>
  row.first_seen === row.last_seen
    ? fecha(row.first_seen)
    : `${fecha(row.first_seen)} a ${fecha(row.last_seen)}`

const fechaCorta = (iso) => (iso ? iso.slice(0, 10) : '—')

// El orden lo da la API (la version mas nueva arriba, "Sin versión" al final):
// DataTable ordena siempre, y por texto "Y9S4" quedaria antes que "Y10S4", asi
// que cada fila lleva su posicion y la tabla arranca ordenada por ella.
const conPosicion = (versiones) => (versiones || []).map((v, i) => ({ ...v, posicion: i }))

const COLUMNAS_EXCLUIDAS = [
  {
    key: 'played_at',
    label: 'Cuándo',
    render: (row) => <Link to={`/partidas/${row.id}`}>{row.played_at.slice(0, 16).replace('T', ' ')}</Link>,
  },
  { key: 'map', label: 'Mapa' },
  { key: 'score', label: 'Marcador', sortable: false },
]

const COLUMNAS_VERSIONES = [
  {
    key: 'game_version',
    label: 'Versión',
    left: true,
    render: (row) => row.game_version || 'Sin versión',
    csv: (row) => row.game_version || 'Sin versión',
  },
  { key: 'matches', label: 'Partidas' },
  { key: 'first', label: 'Primera', render: (row) => fechaCorta(row.first), csv: (row) => fechaCorta(row.first) },
  { key: 'last', label: 'Última', render: (row) => fechaCorta(row.last), csv: (row) => fechaCorta(row.last) },
]

export default function Datos({ filters }) {
  const unknown = useApi('/unknown/')
  const status = useApi('/import/status/')
  const [labels, setLabels] = useState(VACIAS)
  const [saving, setSaving] = useState(false)
  const [flash, setFlash] = useState(null)

  if (unknown.error) return <ErrorBox error={unknown.error} />
  if (unknown.loading && !unknown.data) return <Loading />

  const maps = unknown.data?.maps || []
  const operators = unknown.data?.operators || []
  const gamemodes = unknown.data?.gamemodes || []
  const matchTypes = unknown.data?.match_types || []
  const set = (kind, id) => (event) =>
    setLabels((current) => ({ ...current, [kind]: { ...current[kind], [id]: event.target.value } }))

  const pendientes = Object.values(labels).reduce(
    (n, porId) => n + Object.values(porId).filter((v) => v.trim()).length,
    0,
  )

  const guardar = async () => {
    setSaving(true)
    setFlash(null)
    try {
      const limpiar = (obj) =>
        Object.fromEntries(
          Object.entries(obj)
            .map(([id, name]) => [id, name.trim()])
            .filter(([, name]) => name),
        )
      const result = await post('/overrides/', undefined, {
        maps: limpiar(labels.maps),
        operators: limpiar(labels.operators),
        gamemodes: limpiar(labels.gamemodes),
        match_types: limpiar(labels.match_types),
      })
      setLabels(VACIAS)
      setFlash({
        ok: true,
        text: result.changes.length
          ? `${result.changes.map((c) => `${c.old} → ${c.new}`).join(', ')}. Reetiquetadas ` +
            `${result.matches} partidas y ${result.round_players} rondas de jugador.`
          : 'Etiquetas guardadas. No había nada importado con esos IDs.',
      })
      unknown.reload()
      status.reload()
    } catch (err) {
      setFlash({ ok: false, text: err.message })
    } finally {
      setSaving(false)
    }
  }

  const log = status.data?.log || []
  const filtrosPuestos = textoFiltros(filters)

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Datos</h1>
          <p>
            Qué tan completa está tu base: los IDs que el parser no supo nombrar y lo que falta por
            importar.
          </p>
        </div>
      </div>

      <Aviso flash={flash} />

      {maps.length || operators.length || gamemodes.length || matchTypes.length ? (
        <Panel
          title="Sin identificar"
          hint={
            'Ubisoft cambia los IDs de los mapas revampeados y agrega operadores, modos y tipos ' +
            'de partida, y el parser guarda el ID crudo en vez de inventar un nombre. Ponle el ' +
            'nombre y el historial ya importado se reetiqueta solo: no hay que volver a leer ' +
            'los replays.'
          }
          right={
            <button className="btn primary small" onClick={guardar} disabled={!pendientes || saving}>
              {saving ? 'Guardando...' : `Guardar y reetiquetar${pendientes ? ` (${pendientes})` : ''}`}
            </button>
          }
        >
          {maps.map((row) => (
            <div key={row.id} className="unknown">
              <div className="unknown-head">
                <span className="unknown-id">{row.label}</span>
                <span className="note">
                  {plural(row.matches, 'partida', 'partidas')} ·{' '}
                  {plural(row.rounds, 'ronda', 'rondas')} · {rango(row)}
                </span>
              </div>
              <div>
                <div className="note" style={{ marginBottom: 5 }}>
                  Sitios de bomba vistos. El juego los nombra igual aunque cambie el ID del mapa,
                  así que delatan cuál es:
                </div>
                <div className="unknown-sites">
                  {row.sites.length ? (
                    row.sites.map((site) => (
                      <span key={site} className="chip">
                        {site}
                      </span>
                    ))
                  ) : (
                    <span className="note">Ningún sitio detectado en esas rondas.</span>
                  )}
                </div>
              </div>
              <input
                type="text"
                placeholder="Nombre del mapa (ej: Nighthaven Labs)"
                value={labels.maps[row.id] ?? row.pending}
                onChange={set('maps', row.id)}
                maxLength={32}
              />
            </div>
          ))}

          {operators.map((row) => (
            <div key={row.id} className="unknown">
              <div className="unknown-head">
                <span className="unknown-id">{row.label}</span>
                {row.sides.map((side) => (
                  <SideChip key={side} side={side} />
                ))}
                <span className="note">
                  {plural(row.rounds, 'ronda', 'rondas')} · {rango(row)} ·{' '}
                  {row.mine ? 'lo jugaste tú' : 'solo rivales'}
                </span>
              </div>
              {row.maps.length ? (
                <div className="note">Visto en: {row.maps.join(', ')}</div>
              ) : null}
              <input
                type="text"
                placeholder="Nombre del operador"
                value={labels.operators[row.id] ?? row.pending}
                onChange={set('operators', row.id)}
                maxLength={32}
              />
            </div>
          ))}

          {gamemodes.map((row) => (
            <div key={`modo-${row.id}`} className="unknown">
              <div className="unknown-head">
                <span className="unknown-id">{row.label}</span>
                <span className="note">
                  Modo de juego · {plural(row.matches, 'partida', 'partidas')} · {rango(row)}
                </span>
              </div>
              {row.match_types.length ? (
                <div className="note">Tipos de partida vistos: {row.match_types.join(', ')}</div>
              ) : null}
              <input
                type="text"
                placeholder="Nombre del modo de juego"
                value={labels.gamemodes[row.id] ?? row.pending}
                onChange={set('gamemodes', row.id)}
                maxLength={32}
              />
            </div>
          ))}

          {matchTypes.map((row) => (
            <div key={`tipo-${row.id}`} className="unknown">
              <div className="unknown-head">
                <span className="unknown-id">{row.label}</span>
                <span className="note">
                  Tipo de partida · {plural(row.matches, 'partida', 'partidas')} · {rango(row)}
                </span>
              </div>
              {row.gamemodes.length ? (
                <div className="note">Modos vistos: {row.gamemodes.join(', ')}</div>
              ) : null}
              <input
                type="text"
                placeholder="Nombre del tipo de partida"
                value={labels.match_types[row.id] ?? row.pending}
                onChange={set('match_types', row.id)}
                maxLength={32}
              />
            </div>
          ))}
        </Panel>
      ) : (
        <Panel title="Sin identificar">
          <p className="note" style={{ margin: 0 }}>
            Todo identificado: no hay mapas, operadores, modos ni tipos de partida sin nombre.
            Cuando salga una temporada
            nueva van a aparecer acá solos.
          </p>
        </Panel>
      )}

      <Panel
        title="Importación"
        hint={`Carpeta vigilada: ${status.data?.replay_dir || '—'}`}
      >
        {status.data && !status.data.replay_dir_exists ? (
          <p className="note" style={{ marginTop: 0 }}>
            Esa carpeta no existe en este PC. Si Siege está instalado en otro lado, elige tu
            carpeta <code>MatchReplay</code> en <Link to="/ajustes">Ajustes</Link>.
          </p>
        ) : null}
        <div className="kpis" style={{ marginBottom: 14 }}>
          <div className="stat">
            <div className="label">Carpetas en disco</div>
            <div className="value">{status.data?.folders_on_disk ?? '—'}</div>
          </div>
          <div className="stat">
            <div className="label">Importadas</div>
            <div className="value">{status.data?.folders_imported ?? '—'}</div>
          </div>
          <div className="stat">
            <div className="label">Pendientes</div>
            <div className="value">{status.data?.pending?.length ?? '—'}</div>
            <div className="sub">
              {status.data?.pending?.length
                ? 'Dale a Importar replays arriba'
                : 'Nada esperando'}
            </div>
          </div>
        </div>

        <DataTable
          columns={[
            { key: 'folder', label: 'Carpeta', left: true },
            {
              key: 'started_at',
              label: 'Cuando',
              render: (row) => row.started_at.slice(5, 16).replace('T', ' '),
            },
            {
              key: 'ok',
              label: 'Resultado',
              render: (row) => (
                <span className={`chip ${row.ok ? 'win' : 'loss'}`}>{row.ok ? 'ok' : 'error'}</span>
              ),
            },
            { key: 'rounds', label: 'Rondas' },
            { key: 'message', label: 'Detalle', left: true, dim: true, wrap: true },
          ]}
          rows={log}
          initialSort={{ key: 'started_at', dir: 'desc' }}
          rowKey={(row) => `${row.folder}-${row.started_at}`}
          empty="Todavía no hay importaciones registradas."
        />

        <h3>Partidas por versión del juego</h3>
        <DataTable
          columns={COLUMNAS_VERSIONES}
          rows={conPosicion(status.data?.versions)}
          initialSort={{ key: 'posicion', dir: 'asc' }}
          rowKey={(row) => row.game_version || 'sin-version'}
          csvName="partidas-por-version"
          empty="Todavía no hay partidas importadas."
        />
      </Panel>

      <RondasQueFaltan />

      <Panel
        title="Tus rondas en CSV"
        hint="Una fila por jugador y ronda: los diez de cada ronda que jugaste, con tu fila marcada. Es CSV con comas, para pandas o un script; en Excel en español, ábrelo con Datos > Desde texto/CSV."
      >
        {filtrosPuestos ? (
          <p className="note" style={{ marginTop: 0 }}>
            {filtrosPuestos}
          </p>
        ) : null}
        <div className="ajustes-botones">
          <a className="btn small" href={enlaceRondas(filters)} download>
            Descargar tus rondas (CSV)
          </a>
          {filtrosPuestos ? (
            <a className="btn small" href={enlaceRondas()} download>
              Descargar todas, sin filtros
            </a>
          ) : null}
        </div>
      </Panel>

      <Panel
        title="Fuera de tus números"
        hint="No cuentan en ningún agregado; se vuelven a contar desde su detalle."
      >
        <DataTable
          columns={COLUMNAS_EXCLUIDAS}
          rows={status.data?.excluded || []}
          initialSort={{ key: 'played_at', dir: 'desc' }}
          rowKey={(row) => row.id}
          // sin datos todavia no es lo mismo que ninguna excluida
          empty={status.data ? 'Ninguna partida excluida.' : 'Cargando…'}
        />
      </Panel>
    </>
  )
}
