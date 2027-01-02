import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Bar as RBar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { useApi } from '../api.js'
import Delta from '../components/Delta.jsx'
import EvolucionChart from '../components/EvolucionChart.jsx'
import Filters from '../components/Filters.jsx'
import MapaYSitio from '../components/MapaYSitio.jsx'
import MapasPorSemana from '../components/MapasPorSemana.jsx'
import PrimeraBaja from '../components/PrimeraBaja.jsx'
import { DataTable, EmptyState, ErrorBox, Loading, Panel, SideChip, SinRondasFiltradas, Stat, fmt, pct } from '../components/ui.jsx'
import { MUESTRA_CORTE, filasConPocaMuestra } from '../muestra.js'
import { PARTIDAS_CORTE, conPocasPartidas, filasProrrogaPorLado } from '../prorrogaPorLado.js'
import { conPocasPartidas as pocasTrasDerrotas, filasTrasDerrotas } from '../trasDerrotas.js'
import { hayFiltros, vistaSinRondas } from '../tipoPartida.js'
import { ETIQUETAS_LADO, enlaceDeRonda, filasPorLado, hayPerdidas } from '../perdidasVivo.js'
import { filasUltimaDeMitad } from '../ultimaDeMitad.js'
import { fechaCorta } from '../ultimaVez.js'
import { celdaPartidaDeSesion, textoResumenSesion } from '../resumenSesion.js'
import { avisoPuesto, statsDePuesto } from '../puestoLobby.js'
import { filasDeSerie, notaTendencia } from '../tendenciaPorPartida.js'
import { filasDeCierre, hayCierres } from '../cierres.js'
import { filasDeCambio, filasDePartidas } from '../remontadas.js'
import { MUESTRA_PARTIDAS, filasDeMargen, hayMargen } from '../margen.js'
import { filasPorModo, hayVariosModos } from '../modoDeJuego.js'
import { filasPorTemporada, notaDeTemporadas } from '../temporadas.js'
import { MIN_PARTIDAS_LADO, filasLadoInicialMapa } from '../ladoInicialMapa.js'
import {
  celdasConPocaMuestra,
  filasDeDuracion,
  hayDuracion,
  resumenDeDuracion,
} from '../duracion.js'

const AXIS = { stroke: '#8b98a9', fontSize: 11 }
const TOOLTIP = {
  contentStyle: { background: '#171e29', border: '1px solid #263041', borderRadius: 8 },
  labelStyle: { color: '#8b98a9' },
}

// el KST lleva puntos cuadrados: su verde y el naranja del winrate casi no se
// separan con daltonismo rojo-verde
const METRICAS_POR_PARTIDA = [
  { key: 'winrate', name: 'Rondas ganadas %', color: '#ff8a3d', eje: 'izq', digitos: 0 },
  { key: 'kst_pct', name: 'KST %', color: '#3fb950', eje: 'izq', digitos: 0, punto: 'cuadrado' },
  { key: 'rating', name: 'Rating', color: '#4aa8ff', eje: 'der', digitos: 2, dash: '4 3' },
]

const VENTANAS = [
  { by: 'matches', n: 5, label: '5 partidas' },
  { by: 'matches', n: 10, label: '10 partidas' },
  { by: 'matches', n: 20, label: '20 partidas' },
  { by: 'days', n: 7, label: '7 días' },
  { by: 'days', n: 30, label: '30 días' },
]

const ayudaDeCambio = (minimo) =>
  `Verde si mejoraste, rojo si empeoraste, sin color si no pasa el ruido. El de rondas ganadas tampoco lleva color si faltan ganadores y en algún periodo quedan menos de ${minimo} rondas con ganador.`

/** Mapas u operadores que cambiaron entre los dos periodos, del que mas subio al que mas cayo. */
function TablaDeCambio({ filas, columna, minRows, csvName }) {
  if (!filas?.length) {
    return <p className="dim">Sin muestra en los dos periodos ({minRows}+ rondas en cada uno).</p>
  }
  const rows = filas.map((row) => ({ ...row, key: row.slug != null ? `${row.slug}-${row.map_id}` : `${row.operator}-${row.side}` }))
  return (
    <DataTable
      columns={[
        columnaDeNombre(columna),
        { key: 'previous_rounds', label: 'Rondas antes' },
        { key: 'current_rounds', label: 'Rondas ahora' },
        { key: 'previous_winrate', label: 'Ganadas antes', digits: 0, suffix: '%' },
        { key: 'current_winrate', label: 'Ganadas ahora', digits: 0, suffix: '%' },
        { key: 'delta', label: 'Cambio', help: ayudaDeCambio(minRows), render: (row) => <Delta metric={row} />, csv: (row) => row.delta },
        {
          key: 'noise',
          label: 'Ruido',
          help: 'La misma banda de la tabla de arriba, con las rondas con ganador de esta fila.',
          render: (row) => (row.noise === null ? <span className="dim">—</span> : `±${fmt(row.noise, 1)}`),
          csv: (row) => row.noise,
          dim: true,
        },
        { key: 'previous_rating', label: 'Rating antes', digits: 2 },
        { key: 'current_rating', label: 'Rating ahora', digits: 2 },
      ]}
      rows={rows}
      initialSort={{ key: 'delta', dir: 'desc' }}
      rowKey={(row) => row.key}
      csvName={csvName}
    />
  )
}

function columnaDeNombre(columna) {
  if (columna === 'Mapa') return { key: 'map', label: 'Mapa', left: true }
  return {
    key: 'operator',
    label: 'Operador',
    left: true,
    render: (row) => (
      <>
        {row.operator} <SideChip side={row.side} />
      </>
    ),
    csv: (row) => `${row.operator} (${row.side})`,
  }
}

const MITADES = { first: 'Primera mitad', second: 'Segunda mitad', overtime: 'Prórroga' }
// La tabla de mitades y la de primera ronda se leen una al lado de la otra.
const COLUMNAS_POR_TRAMO = [
  { key: 'tramo', label: 'Tramo', sortable: false, left: true },
  { key: 'rounds', label: 'Rondas', sortable: false },
  { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%', sortable: false },
  { key: 'rating', label: 'Rating', digits: 2, sortable: false, help: 'Aporte por ronda comparado con tu propio promedio: 1.00 es tu ronda típica.' },
  { key: 'kpr', label: 'KPR', digits: 2, sortable: false },
  { key: 'opening_winrate', label: 'Aperturas', digits: 0, suffix: '%', sortable: false },
]
// La prorroga por lado suma la partida a la derecha: las ayudas dicen que la
// unidad cambia, porque la tabla mezcla rondas y partidas.
const COLUMNAS_PRORROGA_POR_LADO = [
  ...COLUMNAS_POR_TRAMO,
  {
    key: 'matches',
    label: 'Partidas',
    sortable: false,
    help: 'Partidas que llegaron a prórroga y la arrancaste de este lado (el de tu primera ronda de prórroga).',
  },
  {
    key: 'match_winrate',
    label: 'Partidas ganadas',
    digits: 0,
    suffix: '%',
    sortable: false,
    help: 'Sobre las que tienen resultado; las incompletas cuentan en Partidas pero no acá.',
  },
]
const APERTURAS = { match_start: 'Ronda 1', side_switch: 'Primera tras el cambio', rest: 'Resto' }
const LADOS = { Attack: 'Ataque', Defense: 'Defensa' }
const RONDA_ANTERIOR = {
  after_win: 'Después de ganar',
  after_loss: 'Después de perder',
  no_previous: 'Sin ronda anterior',
}
const MARCADOR = { ahead: 'Adelante', tied: 'Empatado', behind: 'Atrás', unknown: 'Sin marcador' }
const MATCH_POINT = {
  mine: 'Tu match point',
  theirs: 'Match point rival',
  both: 'Los dos a una ronda',
  normal: 'Sin match point',
  unknown: 'Sin marcador o sin regla',
}
// las etiquetas se arman una vez: la clave del backend es la hora de inicio de la franja
const FRANJAS = Object.fromEntries([0, 3, 6, 9, 12, 15, 18, 21].map((h) => [h, `${h}–${h + 3} h`]))
const DIAS = Object.fromEntries(
  ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'].map((dia, i) => [i + 1, dia]),
)

const SIN_ELIMINACION =
  'Objetivo o tiempo: el .rec de temporadas nuevas no separa plant, defuse ni tiempo agotado; se infiere del reloj.'

/**
 * Porcentaje con el conteo de rondas al lado, para que un 100 % de 2 rondas se
 * vea como tal. En pantalla va el entero que suma 100 con su complemento; el
 * CSV lleva el valor exacto y el conteo.
 */
function columnaCierre(key, label, conteo, help) {
  return {
    key,
    label,
    sortable: false,
    help,
    render: (row) => (row.vista[key] === null ? '—' : `${row.vista[key]}% (${row[conteo]})`),
    csv: (row) =>
      row[key] === null || row[key] === undefined
        ? `(${row[conteo]})`
        : `${String(row[key]).replace('.', ',')} (${row[conteo]})`,
  }
}

/** Winrate de un lado del tramo y las rondas de las que sale; el CSV lleva el winrate exacto. */
function columnaDuracion(lado, label) {
  return {
    key: lado,
    label,
    sortable: false,
    render: (row) => row.vista[lado],
    csv: (row) => {
      const celda = row[lado] || {}
      return celda.winrate === null || celda.winrate === undefined
        ? `(${celda.rounds || 0})`
        : `${String(celda.winrate).replace('.', ',')} (${celda.rounds_decided})`
    },
  }
}

const segundos = (v) => (v === null || v === undefined ? '—' : `${Math.round(v)} s`)

// la fila trae la partida como objeto: sin `csv` el archivo diria [object Object]
function columnaPartidaDeSesion(key, label, extremo) {
  return {
    key,
    label,
    sortable: false,
    help: `La partida de ${extremo} rating de la sesión, entre las que pasan los filtros. Hace falta más de una partida.`,
    render: (row) => {
      const celda = celdaPartidaDeSesion(row[key])
      return celda ? <Link to={`/partidas/${celda.id}`}>{celda.texto}</Link> : '—'
    },
    csv: (row) => celdaPartidaDeSesion(row[key])?.texto ?? '',
  }
}

/** Lista chica de remontadas o derrumbes, con enlace al detalle de cada partida. */
function TablaDePartidas({ partidas, clave, columna, total, vacio, csvName }) {
  const rows = filasDePartidas(partidas, clave)
  if (!rows.length) return <p className="note">{vacio}</p>
  return (
    <>
      <DataTable
        columns={[
          {
            key: 'fecha',
            label: 'Cuándo',
            sortable: false,
            render: (row) => <Link to={`/partidas/${row.match_id}`}>{row.fecha}</Link>,
          },
          { key: 'map', label: 'Mapa', sortable: false, left: true },
          { key: 'score', label: 'Final', sortable: false },
          { key: 'diferencia', label: columna, sortable: false },
        ]}
        rows={rows}
        initialSort={{ key: 'orden', dir: 'asc' }}
        rowKey={(row) => row.match_id}
        csvName={csvName}
      />
      {total > rows.length ? <p className="note">Se muestran {rows.length} de {total}.</p> : null}
    </>
  )
}

/** Tabla de un corte de Tendencias: una fila por tramo, en el orden del backend. */
function TablaDeCorte({ filas, columna, etiquetas, rowKey, csvName }) {
  const rows = (filas || []).map((row, orden) => ({
    ...row,
    orden,
    tramo: etiquetas[row[rowKey]] || row[rowKey],
  }))
  return (
    <DataTable
      columns={[
        { key: 'tramo', label: columna, sortable: false, left: true },
        { key: 'rounds', label: 'Rondas', sortable: false },
        { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%', sortable: false },
        { key: 'rating', label: 'Rating', digits: 2, sortable: false, help: 'Aporte por ronda comparado con tu propio promedio: 1.00 es tu ronda típica.' },
        { key: 'kpr', label: 'KPR', digits: 2, sortable: false },
        { key: 'opening_winrate', label: 'Aperturas', digits: 0, suffix: '%', sortable: false },
      ]}
      rows={rows}
      initialSort={{ key: 'orden', dir: 'asc' }}
      rowKey={(row) => row[rowKey]}
      csvName={csvName}
    />
  )
}

export default function Trends({ filters, setFilters, runImport, importing }) {
  const { data, error, loading } = useApi('/trends/', { ...filters, limit: 60 })
  const sesiones = useApi('/sessions/', filters)
  const [ventana, setVentana] = useState(1)
  // { start, ok }: que sesion se copio y si el navegador dejo; el aviso nombra la
  // sesion porque queda a la vista aunque cambien los filtros o el orden
  const [copia, setCopia] = useState(null)

  async function copiarSesion(sesion) {
    // Sin console: un portapapeles negado es esperable (permisos, http) y se avisa en la pagina
    if (!navigator.clipboard?.writeText) {
      setCopia({ start: sesion.start, ok: false })
      return
    }
    try {
      await navigator.clipboard.writeText(textoResumenSesion(sesion))
      setCopia({ start: sesion.start, ok: true })
    } catch {
      setCopia({ start: sesion.start, ok: false })
    }
  }
  const rango = VENTANAS[ventana]
  const progreso = useApi('/compare/', { ...filters, by: rango.by, n: rango.n })

  if (error) return <ErrorBox error={error} />
  if (loading && !data) return <Loading />
  const vista = vistaSinRondas({ vacio: !data?.by_match?.length, filtros: filters, cargando: loading })
  if (vista === 'importar') return <EmptyState onImport={runImport} importing={importing} />
  if (vista === 'filtrado') {
    return <SinRondasFiltradas titulo="Tendencias" filtros={<Filters value={filters} onChange={setFilters} showSession />} />
  }

  const byDay = data.by_day.map((row) => ({ ...row, dia: row.day.slice(5) }))
  const byMatch = filasDeSerie(data.by_match)
  const byRound = data.by_round_number.map((row) => ({
    ...row,
    ronda: `R${row.round_number + 1}`,
  }))
  const porMitad = (data.by_half ?? []).map((row, orden) => ({
    ...row,
    orden,
    tramo: MITADES[row.half] || row.half,
  }))
  const prorrogaPorLado = filasProrrogaPorLado(data.by_overtime_side, data.by_overtime_start_side)
  const porApertura = (data.by_half_opener ?? []).map((row, orden) => ({
    ...row,
    orden,
    tramo: APERTURAS[row.opener] || row.opener,
  }))
  const porCierreDeMitad = filasUltimaDeMitad(data.by_half_closer)
  const porLadoInicial = (data.by_start_side ?? []).map((row, orden) => ({
    ...row,
    orden,
    lado: LADOS[row.side] || row.side,
  }))
  const ladoInicialPorMapa = filasLadoInicialMapa(data.by_start_side_map)
  const porAnterior = data.by_previous_round ?? []
  // sin marcador es ruido de replays viejos: solo se muestra si tiene rondas
  const porMarcador = (data.by_score_state ?? []).filter(
    (row) => row.score_state !== 'unknown' || row.rounds > 0,
  )
  const porMatchPoint = (data.by_match_point ?? []).filter(
    (row) => row.match_point !== 'unknown' || row.rounds > 0,
  )
  const cierres = filasDeCierre(data.round_endings)
  const remontadas = data.comebacks
  const margen = data.by_margin
  const filasMargen = filasDeMargen(margen)
  const duracion = data.by_round_length
  const porHora = data.by_hour ?? []
  const porModo = filasPorModo(data.by_gamemode)
  const porTemporada = filasPorTemporada(data.by_season)
  const notaTemporadas = notaDeTemporadas(porTemporada, hayFiltros(filters))
  const porDia = data.by_weekday ?? []
  const matas = data.kills_by_time || []
  const muertes = data.deaths_by_time || []
  const timing = data.death_timing
  // Ataque y despues defensa, cada uno en el orden de tramos del backend: `orden` lo fija al ordenar
  const apertura = data.opening_timing
    ? [
        ...data.opening_timing.attack.map((f) => ({ ...f, side: 'Attack' })),
        ...data.opening_timing.defense.map((f) => ({ ...f, side: 'Defense' })),
      ].map((f, orden) => ({ ...f, orden }))
    : []
  const porPosicion = sesiones.data?.by_position || []
  const trasDerrotas = filasTrasDerrotas(sesiones.data?.by_losing_streak)
  const horas = Math.round((sesiones.data?.gap_minutes || 120) / 60)

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Tendencias</h1>
          <p>Cómo se mueven tus números en el tiempo y en qué momento de la partida te caes.</p>
        </div>
      </div>

      <Filters value={filters} onChange={setFilters} showSession />

      {progreso.data ? (
        <Panel
          title="Progreso"
          hint={
            'Lo reciente contra lo inmediatamente anterior. La banda de ruido es cuánto se mueve ' +
            'sola una métrica con esta cantidad de rondas: si el cambio no la pasa, no es un ' +
            'cambio. Solo se calcula para porcentajes; en el resto la flecha es solo la dirección.'
          }
          right={
            <label className="note" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              Ventana
              <select value={ventana} onChange={(e) => setVentana(Number(e.target.value))}>
                {VENTANAS.map((v, i) => (
                  <option key={v.label} value={i}>
                    Últimas {v.label}
                  </option>
                ))}
              </select>
            </label>
          }
        >
          {progreso.data.enough_sample ? null : (
            <div className="flash bad" style={{ marginTop: 0 }}>
              Muestra insuficiente: {progreso.data.current.rounds} rondas contra{' '}
              {progreso.data.previous.rounds}, y hacen falta {progreso.data.min_rounds} de cada
              lado. Los números están abajo, pero no alcanzan para decir que algo cambió.
            </div>
          )}

          <DataTable
            columns={[
              { key: 'label', label: 'Metrica', sortable: false, left: true },
              {
                key: 'previous',
                label: progreso.data.previous.label,
                render: (row) => fmt(row.previous, row.suffix === '' ? 2 : 0, row.suffix),
                csv: (row) => row.previous,
              },
              {
                key: 'current',
                label: progreso.data.current.label,
                render: (row) => fmt(row.current, row.suffix === '' ? 2 : 0, row.suffix),
                csv: (row) => row.current,
              },
              { key: 'delta', label: 'Cambio', help: ayudaDeCambio(progreso.data.min_rounds), render: (row) => <Delta metric={row} /> },
              {
                key: 'noise',
                label: 'Ruido',
                help: 'Error estándar de la diferencia: el tamaño típico de un cambio que no significa nada.',
                render: (row) => (row.noise === null ? <span className="dim">—</span> : `±${fmt(row.noise, 1)}`),
                dim: true,
              },
            ]}
            rows={progreso.data.metrics}
            initialSort={{ key: 'label', dir: 'asc' }}
            rowKey={(row) => row.key}
            csvName="progreso"
          />

          <h3>Mapas</h3>
          <TablaDeCambio
            filas={progreso.data.by_map}
            columna="Mapa"
            minRows={progreso.data.min_rows}
            csvName="progreso-mapas"
          />

          <h3>Operadores</h3>
          <TablaDeCambio
            filas={progreso.data.by_operator}
            columna="Operador"
            minRows={progreso.data.min_rows}
            csvName="progreso-operadores"
          />
        </Panel>
      ) : null}

      <Panel title="Por día de juego" hint="Cada punto es una sesión. Sirve para ver si mejoras o si solo tuviste un buen día.">
        <div style={{ height: 260 }}>
          <ResponsiveContainer>
            <LineChart data={byDay} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
              <CartesianGrid stroke="#263041" strokeDasharray="3 3" />
              <XAxis dataKey="dia" {...AXIS} />
              <YAxis yAxisId="pct" domain={[0, 100]} {...AXIS} />
              <YAxis yAxisId="kpr" orientation="right" domain={[0, 'auto']} {...AXIS} />
              <Tooltip {...TOOLTIP} formatter={(v, n) => [fmt(v, n === 'KPR' ? 2 : 0), n]} />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              <Line yAxisId="pct" type="monotone" dataKey="winrate" name="Rondas ganadas %" stroke="#ff8a3d" strokeWidth={2} />
              <Line yAxisId="pct" type="monotone" dataKey="opening_winrate" name="Aperturas %" stroke="#4aa8ff" strokeWidth={2} />
              <Line yAxisId="pct" type="monotone" dataKey="kst_pct" name="KST %" stroke="#3fb950" strokeWidth={2} />
              <Line yAxisId="kpr" type="monotone" dataKey="kpr" name="KPR" stroke="#d29922" strokeWidth={2} strokeDasharray="4 3" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </Panel>

      <Panel title="Por partida" hint="Orden cronológico, de la más vieja a la más reciente.">
        <EvolucionChart series={byMatch} metricas={METRICAS_POR_PARTIDA} />
        <p className="note">{notaTendencia(byMatch, data.match_window)}</p>
      </Panel>

      <MapasPorSemana filters={filters} />

      <PuestoEnElLobby data={data.lobby_rank} />

      {porPosicion.length > 2 ? (
        <Panel
          title="Curva de la sesión"
          hint={`Cómo rindes según si fue tu primera partida de la noche o la quinta. Una sesión se corta después de ${horas} horas sin jugar (SESSION_GAP_MINUTES en el .env).`}
        >
          <div style={{ height: 220 }}>
            <ResponsiveContainer>
              <BarChart data={porPosicion} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
                <CartesianGrid stroke="#263041" strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" {...AXIS} />
                <YAxis domain={[0, 100]} {...AXIS} />
                <Tooltip
                  {...TOOLTIP}
                  labelFormatter={(l) => `${l} partida de la sesión`}
                  formatter={(v, n) => [fmt(v, 0), n]}
                />
                <RBar dataKey="winrate" name="Rondas ganadas %" fill="#ff8a3d" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <DataTable
            columns={[
              { key: 'label', label: 'Partida', sortable: false },
              { key: 'matches', label: 'Partidas' },
              { key: 'rounds', label: 'Rondas' },
              { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%' },
              { key: 'rating', label: 'Rating', digits: 2, help: 'Aporte por ronda comparado con tu propio promedio: 1.00 es tu ronda típica.' },
              { key: 'kpr', label: 'KPR', digits: 2 },
              { key: 'kd', label: 'K/D', digits: 2 },
              { key: 'opening_winrate', label: 'Aperturas', digits: 0, suffix: '%' },
              {
                key: 'avg_death_elapsed',
                label: 'Mueres a los',
                render: (row) => (row.avg_death_elapsed ? `${Math.round(row.avg_death_elapsed)}s` : '—'),
              },
            ]}
            rows={porPosicion}
            initialSort={{ key: 'position', dir: 'asc' }}
            rowKey={(row) => row.position}
            csvName="curva-de-sesion"
          />
        </Panel>
      ) : null}

      {sesiones.data ? (
        <Panel
          title="Después de perder seguido"
          hint="Winrate de la partida siguiente según cuántas derrotas seguidas llevabas en esa sesión. Las rachas se cuentan con todas tus partidas; los filtros eligen qué partidas se cuentan. Lado, operador y sitio no aplican: una partida tiene los dos lados."
        >
          {trasDerrotas.length ? (
            <>
              <DataTable
                columns={[
                  { key: 'tramo', label: 'Tramo', left: true, sortable: false },
                  { key: 'matches', label: 'Partidas' },
                  {
                    key: 'decided',
                    label: 'Decididas',
                    help: 'Partidas con ganador: los empates y las que quedaron sin cerrar cuentan en Partidas y no acá.',
                  },
                  { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%' },
                ]}
                rows={trasDerrotas}
                initialSort={{ key: 'streak', dir: 'asc' }}
                rowKey={(row) => row.streak}
                csvName="despues-de-perder-seguido"
              />
              {pocasTrasDerrotas(trasDerrotas) ? (
                <p className="note">
                  Ojo: algún tramo tiene menos de {PARTIDAS_CORTE} partidas decididas; el porcentaje puede ser varianza.
                </p>
              ) : null}
            </>
          ) : (
            <p className="note">Todavía no hay partidas con estos filtros.</p>
          )}
        </Panel>
      ) : null}

      {sesiones.data?.sessions?.length ? (
        <Panel title="Sesiones" hint="Cada bloque de juego, de la más reciente hacia atrás.">
          {copia && (
            <p className="note" role="status">
              {copia.ok
                ? `Sesión copiada (${copia.start.slice(5, 16).replace('T', ' ')})`
                : 'No se pudo copiar: el navegador no dio acceso al portapapeles.'}
            </p>
          )}
          <DataTable
            columns={[
              {
                key: 'start',
                label: 'Cuando',
                render: (row) => row.start.slice(5, 16).replace('T', ' '),
              },
              { key: 'matches', label: 'Partidas' },
              {
                key: 'wins',
                label: 'Resultado',
                sortable: false,
                help: 'Partidas ganadas y perdidas. Las que no tienen resultado no son ni una ni otra.',
                render: (row) => `${row.wins}G ${row.losses}P`,
                csv: (row) => `${row.wins}-${row.losses}`,
              },
              { key: 'hours', label: 'Duro', render: (row) => `${row.hours}h` },
              { key: 'rounds', label: 'Rondas' },
              { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%' },
              { key: 'rating', label: 'Rating', digits: 2, help: 'Aporte por ronda comparado con tu propio promedio: 1.00 es tu ronda típica.' },
              columnaPartidaDeSesion('best_match', 'Mejor', 'mayor'),
              columnaPartidaDeSesion('worst_match', 'Peor', 'menor'),
              { key: 'kd', label: 'K/D', digits: 2 },
              { key: 'kpr', label: 'KPR', digits: 2 },
              { key: 'kst_pct', label: 'KST', digits: 0, suffix: '%' },
              {
                key: 'copiar',
                label: 'Copiar',
                soloLector: true,
                sortable: false,
                csv: false,
                render: (row) => (
                  <button type="button" className="btn small" onClick={() => copiarSesion(row)}>
                    Copiar
                  </button>
                ),
              },
            ]}
            rows={sesiones.data.sessions}
            initialSort={{ key: 'start', dir: 'desc' }}
            rowKey={(row) => row.index}
            csvName="sesiones"
          />
        </Panel>
      ) : null}

      {matas.length ? (
        <Panel
          title="Cuándo matas"
          hint={
            'En qué momento de la fase de acción sacas tus bajas a rivales. Si se juntan al ' +
            'principio tu impacto está en la apertura; si están al final, en el cierre. Los ' +
            'segundos son de fase de acción, no del reloj de la ronda.'
          }
        >
          <div style={{ height: 240 }}>
            <ResponsiveContainer>
              <BarChart data={matas} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
                <CartesianGrid stroke="#263041" strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" {...AXIS} />
                <YAxis {...AXIS} />
                <Tooltip {...TOOLTIP} formatter={(v, n) => [fmt(v, 0), n]} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <RBar dataKey="attack" name="Ataque" stackId="lado" fill="#ff8a3d" radius={[0, 0, 0, 0]} />
                <RBar dataKey="defense" name="Defensa" stackId="lado" fill="#4aa8ff" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <DataTable
            columns={[
              { key: 'label', label: 'Tramo', sortable: false, left: true },
              { key: 'kills', label: 'Bajas' },
              { key: 'pct', label: 'Del total', digits: 0, suffix: '%' },
              { key: 'attack', label: 'Ataque' },
              { key: 'defense', label: 'Defensa' },
            ]}
            rows={matas}
            initialSort={{ key: 'start', dir: 'asc' }}
            rowKey={(row) => row.start}
            csvName="cuando-matas"
          />
        </Panel>
      ) : null}

      {muertes.length ? (
        <Panel
          title="Cuándo mueres"
          hint={
            'El promedio esconde la forma: morir siempre a los 100s no es lo mismo que morir ' +
            'la mitad de las veces a los 20 y la otra mitad a los 170, y las dos cosas se ' +
            'arreglan distinto. Los segundos son de fase de acción, no del reloj de la ronda.'
          }
        >
          <div style={{ height: 240 }}>
            <ResponsiveContainer>
              <BarChart data={muertes} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
                <CartesianGrid stroke="#263041" strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="label" {...AXIS} />
                <YAxis {...AXIS} />
                <Tooltip {...TOOLTIP} formatter={(v, n) => [fmt(v, 0), n]} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <RBar dataKey="attack" name="Ataque" stackId="lado" fill="#ff8a3d" radius={[0, 0, 0, 0]} />
                <RBar dataKey="defense" name="Defensa" stackId="lado" fill="#4aa8ff" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {timing ? (
            <div className="kpis" style={{ marginTop: 12 }}>
              {[
                { lado: 'Ataque', fila: timing.attack },
                { lado: 'Defensa', fila: timing.defense },
              ].map(({ lado, fila }) => (
                <React.Fragment key={lado}>
                  <div className="stat">
                    <div className="label">{lado}: sales muy temprano</div>
                    <div className="value">{fmt(fila.first30_pct, 0, '%')}</div>
                    <div className="sub">
                      {fila.first30} de {fila.deaths} muertes en los primeros 30s de acción
                    </div>
                  </div>
                  <div className="stat">
                    <div className="label">{lado}: te quedas sin tiempo</div>
                    <div className="value">{fmt(fila.last30_pct, 0, '%')}</div>
                    <div className="sub">
                      {fila.last30} de {fila.deaths} con menos de 30s de reloj
                    </div>
                  </div>
                </React.Fragment>
              ))}
            </div>
          ) : null}

          <DataTable
            columns={[
              { key: 'label', label: 'Tramo', sortable: false, left: true },
              { key: 'deaths', label: 'Muertes' },
              { key: 'pct', label: 'Del total', digits: 0, suffix: '%' },
              { key: 'attack', label: 'Ataque' },
              { key: 'defense', label: 'Defensa' },
              {
                key: 'untraded_pct',
                label: 'Sin trade',
                digits: 0,
                suffix: '%',
                help: 'De las muertes de ese tramo, cuántas quedaron sin vengar.',
              },
            ]}
            rows={muertes}
            initialSort={{ key: 'start', dir: 'asc' }}
            rowKey={(row) => row.start}
            csvName="cuando-mueres"
          />
        </Panel>
      ) : null}

      {apertura.some((f) => f.rounds > 0) ? (
        <Panel
          title="Cuándo llega la apertura"
          hint={
            'Segundo de la fase de acción en que cae la primera baja de la ronda, sea de quien sea. ' +
            'Si en defensa pierdes las que llegan temprano, te abren de entrada; si en ataque las ' +
            'tardías te cuestan, tardas en forzar el primer duelo.'
          }
        >
          <DataTable
            columns={[
              { key: 'side', label: 'Lado', left: true, sortable: false, render: (row) => <SideChip side={row.side} /> },
              { key: 'label', label: 'Tramo', left: true, sortable: false },
              { key: 'rounds', label: 'Rondas' },
              { key: 'winrate', label: 'Winrate', digits: 0, suffix: '%' },
              {
                key: 'opening_won_pct',
                label: 'Primera baja tuya',
                digits: 0,
                suffix: '%',
                help: 'De esas rondas, en cuántas la primera baja la hizo tu equipo.',
              },
            ]}
            rows={apertura}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => `${row.side}-${row.key}`}
            csvName="apertura-por-tiempo"
          />
        </Panel>
      ) : null}

      <PrimeraBaja filters={filters} />

      {porMitad.length ? (
        <Panel
          title="Por mitad de la partida"
          hint={
            'Primera mitad: las rondas en el lado con que arrancaste. ' +
            'Si la segunda o la prórroga caen, el problema es cerrar, no empezar.'
          }
        >
          <DataTable
            columns={COLUMNAS_POR_TRAMO}
            rows={porMitad}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => row.half}
            csvName="por-mitad"
          />
          <h3 style={{ margin: '16px 0 8px' }}>Prórroga por lado</h3>
          {prorrogaPorLado.length ? (
            <>
              <DataTable
                columns={COLUMNAS_PRORROGA_POR_LADO}
                rows={prorrogaPorLado}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.side}
                csvName="prorroga-por-lado"
              />
              {filasConPocaMuestra(prorrogaPorLado).length ? (
                <p className="note">
                  Ojo: alguna fila tiene menos de {MUESTRA_CORTE} rondas; la diferencia puede ser varianza.
                </p>
              ) : null}
              {conPocasPartidas(prorrogaPorLado) ? (
                <p className="note">
                  Ojo: algún lado tiene menos de {PARTIDAS_CORTE} partidas a prórroga; el porcentaje de partidas puede ser
                  varianza.
                </p>
              ) : null}
            </>
          ) : (
            <p className="note">Sin rondas de prórroga con estos filtros.</p>
          )}
          {porApertura.length ? (
            <>
              <h3 style={{ margin: '16px 0 8px' }}>Primera ronda de cada lado</h3>
              <DataTable
                columns={COLUMNAS_POR_TRAMO}
                rows={porApertura}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.opener}
                csvName="primera-ronda-de-cada-lado"
              />
              {filasConPocaMuestra(porApertura).length ? (
                <p className="note">
                  Ojo: alguna fila tiene menos de {MUESTRA_CORTE} rondas; la diferencia puede ser varianza.
                </p>
              ) : null}
            </>
          ) : null}
          <h3 style={{ margin: '16px 0 8px' }}>Última ronda antes del cambio de lado</h3>
          {porCierreDeMitad.length ? (
            <>
              <DataTable
                columns={[
                  { key: 'tramo', label: 'Tramo', sortable: false, left: true },
                  { key: 'rounds', label: 'Rondas', sortable: false },
                  { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%', sortable: false, help: 'Sobre las rondas con ganador.' },
                ]}
                rows={porCierreDeMitad}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.clave}
                csvName="ultima-ronda-antes-del-cambio"
              />
              {filasConPocaMuestra(porCierreDeMitad).length ? (
                <p className="note">
                  Ojo: alguna fila tiene menos de {MUESTRA_CORTE} rondas; la diferencia puede ser varianza.
                </p>
              ) : null}
            </>
          ) : (
            <p className="note">Ninguna última ronda antes del cambio de lado con estos filtros.</p>
          )}
          <h3 style={{ margin: '16px 0 8px' }}>Según el lado con que arrancas</h3>
          <DataTable
            columns={[
              { key: 'lado', label: 'Lado', sortable: false, left: true },
              { key: 'matches', label: 'Partidas', sortable: false },
              { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%', sortable: false, help: 'Partidas ganadas sobre las que tienen resultado.' },
            ]}
            rows={porLadoInicial}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => row.side}
            csvName="por-lado-inicial"
          />
          <h3 style={{ margin: '16px 0 8px' }}>Lado inicial por mapa</h3>
          {ladoInicialPorMapa.length ? (
            <>
              <DataTable
                columns={[
                  { key: 'map', label: 'Mapa', left: true },
                  { key: 'attack_matches', label: 'Partidas en ataque' },
                  { key: 'attack_winrate', label: 'Ganadas en ataque', digits: 1, suffix: '%', help: 'Partidas ganadas arrancando en ataque, sobre las que tienen resultado.' },
                  { key: 'defense_matches', label: 'Partidas en defensa' },
                  { key: 'defense_winrate', label: 'Ganadas en defensa', digits: 1, suffix: '%', help: 'Partidas ganadas arrancando en defensa, sobre las que tienen resultado.' },
                  { key: 'delta', label: 'Diferencia', digits: 1, suffix: ' pts', help: 'Ataque menos defensa. Si no supera el margen de ruido, es varianza.' },
                  { key: 'margin', label: 'Margen (± pts)', digits: 1, help: 'Dos errores estándar de la diferencia.' },
                  { key: 'veredicto', label: 'Veredicto', left: true, sortable: false },
                ]}
                rows={ladoInicialPorMapa}
                initialSort={{ key: 'matches', dir: 'desc' }}
                rowKey={(row) => `${row.slug}-${row.map_id}`}
                csvName="lado-inicial-por-mapa"
              />
              <p className="note">
                Un lado necesita {MIN_PARTIDAS_LADO} partidas con resultado para tener porcentaje.
              </p>
            </>
          ) : (
            <p className="note">Todavía no hay partidas con lado inicial conocido.</p>
          )}
        </Panel>
      ) : null}

      {porAnterior.length ? (
        <Panel
          title="Después de ganar o perder la ronda anterior"
          hint={
            filasConPocaMuestra(porAnterior).length
              ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
              : 'Si después de perder tu winrate o tu rating caen más que tu promedio, la ronda perdida te sigue pesando.'
          }
        >
          <TablaDeCorte
            filas={porAnterior}
            columna="Ronda anterior"
            etiquetas={RONDA_ANTERIOR}
            rowKey="previous"
            csvName="ronda-anterior"
          />
        </Panel>
      ) : null}

      {porMarcador.length ? (
        <Panel
          title="Según el marcador"
          hint={
            filasConPocaMuestra(porMarcador).length
              ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
              : 'Cómo rindes según cómo iba la partida antes de la ronda.'
          }
        >
          <TablaDeCorte
            filas={porMarcador}
            columna="Marcador"
            etiquetas={MARCADOR}
            rowKey="score_state"
            csvName="segun-marcador"
          />
        </Panel>
      ) : null}

      {porMatchPoint.length ? (
        <Panel
          title="Match point"
          hint={
            filasConPocaMuestra(porMatchPoint).length
              ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
              : 'Rondas que podían cerrar la partida. Por ahora solo ranked: los otros modos no tienen regla confirmada.'
          }
        >
          <TablaDeCorte
            filas={porMatchPoint}
            columna="Match point"
            etiquetas={MATCH_POINT}
            rowKey="match_point"
            csvName="match-point"
          />
        </Panel>
      ) : null}

      {remontadas ? (
        <Panel
          title="Remontadas y derrumbes"
          hint="Partidas que ganaste yendo 2 o más rondas abajo, y las que perdiste yendo 2 o más arriba. Solo cuentan partidas desde Y9S4, que traen el marcador."
        >
          {remontadas.matches_known === 0 ? (
            <p className="note">Sin partidas con marcador conocido (hace falta Y9S4 o posterior).</p>
          ) : (
            <>
              <h3>Remontadas</h3>
              <TablaDePartidas
                partidas={remontadas.remontadas}
                clave="max_deficit"
                columna="Peor marcador"
                total={remontadas.remontadas_total}
                vacio="Ninguna remontada de 2 o más rondas todavía."
                csvName="remontadas"
              />
              <h3>Derrumbes</h3>
              <TablaDePartidas
                partidas={remontadas.derrumbes}
                clave="max_lead"
                columna="Mejor marcador"
                total={remontadas.derrumbes_total}
                vacio="Ningún derrumbe de 2 o más rondas todavía."
                csvName="derrumbes"
              />
              <h3>Por diferencia al cambio de lado</h3>
              <DataTable
                columns={[
                  { key: 'tramo', label: 'Diferencia', sortable: false, left: true,
                    help: 'Tus rondas menos las del rival antes de la primera ronda de la segunda mitad.' },
                  { key: 'matches', label: 'Partidas', sortable: false },
                  { key: 'wins', label: 'Ganadas', sortable: false },
                  { key: 'winrate', label: 'Winrate', digits: 0, suffix: '%', sortable: false },
                ]}
                rows={filasDeCambio(remontadas.by_side_change_diff)}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.diff}
                csvName="cambio-de-lado"
              />
            </>
          )}
        </Panel>
      ) : null}

      {margen ? (
        <Panel
          title="Partidas cerradas y holgadas"
          hint={
            filasConPocaMuestra(filasMargen.map((f) => ({ rounds: f.matches })), MUESTRA_PARTIDAS).length
              ? `Ojo: algún tramo tiene menos de ${MUESTRA_PARTIDAS} partidas; la diferencia puede ser varianza.`
              : 'Margen final de la partida. Solo desde Y9S4.'
          }
        >
          {hayMargen(margen) ? (
            <>
              <DataTable
                columns={[
                  { key: 'tramo', label: 'Margen', sortable: false, left: true,
                    help: 'Diferencia de rondas del marcador final. Una partida que fue a prórroga cuenta como prórroga aunque termine 2 arriba.' },
                  { key: 'matches', label: 'Partidas', sortable: false },
                  { key: 'wins', label: 'Ganadas', sortable: false },
                  { key: 'winrate', label: 'Winrate', digits: 0, suffix: '%', sortable: false },
                  { key: 'rating', label: 'Rating', digits: 2, sortable: false, help: 'Sobre todas tus rondas de esas partidas.' },
                  { key: 'kpr', label: 'KPR', digits: 2, sortable: false },
                ]}
                rows={filasMargen}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.margin}
                csvName="por-margen"
              />
              {margen.matches_excluded > 0 ? (
                <p className="note">
                  {margen.matches_excluded} {margen.matches_excluded === 1 ? 'partida quedó' : 'partidas quedaron'} fuera (anteriores a Y9S4, empates o sin resultado).
                </p>
              ) : null}
            </>
          ) : (
            <p className="note">Sin partidas con margen legible: hace falta Y9S4 o posterior, y que la partida tenga ganador.</p>
          )}
        </Panel>
      ) : null}

      {hayCierres(cierres) ? (
        <Panel
          title="Cómo se cierran tus rondas"
          hint={
            filasConPocaMuestra(cierres).length
              ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
              : 'Si en defensa pierdes casi todo por eliminación, el problema son los duelos; si pierdes sin eliminación, es el tiempo o el objetivo.'
          }
        >
          <DataTable
            columns={[
              { key: 'lado', label: 'Lado', sortable: false, left: true },
              { key: 'rounds', label: 'Rondas', sortable: false },
              columnaCierre('won_elimination_pct', 'Ganadas por eliminación', 'won_elimination',
                'De tus ganadas con dato, cuántas terminaron con el otro equipo eliminado. Entre paréntesis, las rondas.'),
              columnaCierre('won_other_pct', 'Ganadas sin eliminación', 'won_other', SIN_ELIMINACION),
              columnaCierre('lost_elimination_pct', 'Perdidas por eliminación', 'lost_elimination',
                'De tus perdidas con dato, cuántas terminaron con tu equipo eliminado. Entre paréntesis, las rondas.'),
              columnaCierre('lost_other_pct', 'Perdidas sin eliminación', 'lost_other', SIN_ELIMINACION),
              { key: 'unknown', label: 'Sin dato', sortable: false, help: 'Rondas sin ganador o sin condición de cierre.' },
            ]}
            rows={cierres}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => row.side}
            csvName="como-se-cierran"
          />
        </Panel>
      ) : null}

      {duracion ? (
        <Panel
          title="Rondas cortas y largas"
          hint={
            celdasConPocaMuestra(duracion).length
              ? `Ojo: alguna celda tiene menos de ${MUESTRA_CORTE} rondas con ganador; la diferencia puede ser varianza.`
              : 'Winrate según cuánto duró la fase de acción y, entre paréntesis, de cuántas rondas con ganador sale. Llegar al final del reloj cae en 135 s o más: en ataque es derrota y en defensa victoria.'
          }
        >
          {hayDuracion(duracion) ? (
            <>
              <DataTable
                columns={[
                  { key: 'tramo', label: 'Duración', sortable: false, left: true,
                    help: 'Segundos de la fase de acción, del reloj de la ronda. Posible plant: el reloj se cortó arriba de 5 s sin barrida; esas rondas no entran en ningún tramo.' },
                  columnaDuracion('Attack', 'Ataque'),
                  columnaDuracion('Defense', 'Defensa'),
                  columnaDuracion('total', 'Total'),
                  { key: 'rating', label: 'Rating', digits: 2, sortable: false, help: 'Sobre el total del tramo.' },
                  { key: 'kpr', label: 'KPR', digits: 2, sortable: false },
                ]}
                rows={filasDeDuracion(duracion)}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.length}
                csvName="por-duracion"
              />
              <h3>Cuánto tardas en ganar y en perder</h3>
              <DataTable
                columns={[
                  { key: 'lado', label: 'Lado', sortable: false, left: true },
                  { key: 'rounds', label: 'Rondas', sortable: false },
                  { key: 'avg_duration_won', label: 'Ganadas en', sortable: false,
                    render: (row) => segundos(row.avg_duration_won),
                    help: 'Duración promedio de tus rondas ganadas, sin posible plant ni rondas sin ganador.' },
                  { key: 'avg_duration_lost', label: 'Perdidas en', sortable: false,
                    render: (row) => segundos(row.avg_duration_lost) },
                ]}
                rows={resumenDeDuracion(duracion)}
                initialSort={{ key: 'orden', dir: 'asc' }}
                rowKey={(row) => row.clave}
                csvName="duracion-promedio"
              />
            </>
          ) : (
            <p className="note">Sin rondas con reloj legible.</p>
          )}
          {duracion.rounds_unknown_clock > 0 ? (
            <p className="note">
              {duracion.rounds_unknown_clock} {duracion.rounds_unknown_clock === 1 ? 'ronda sin reloj quedó' : 'rondas sin reloj quedaron'} fuera.
            </p>
          ) : null}
        </Panel>
      ) : null}

      <MapaYSitio filters={filters} />

      <PerdidasVivo filters={filters} />

      <Panel
        title="Por temporada"
        hint={
          filasConPocaMuestra(porTemporada).length
            ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
            : 'Tus números en cada temporada del juego, según la versión que grabó el replay: una partida del día del cambio puede quedar en la anterior.'
        }
      >
        <DataTable
          columns={[
            { key: 'temporada', label: 'Temporada', left: true, sortable: false },
            { key: 'matches', label: 'Partidas' },
            {
              key: 'match_winrate',
              label: 'Ganadas',
              digits: 0,
              suffix: '%',
              help: 'Partidas ganadas sobre las que tienen resultado.',
            },
            { key: 'rounds', label: 'Rondas' },
            { key: 'winrate', label: 'Rondas ganadas', digits: 0, suffix: '%' },
            { key: 'kd', label: 'K/D', digits: 2 },
            { key: 'rating', label: 'Rating', digits: 2 },
          ]}
          rows={porTemporada}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(r) => r.season || 'sin-temporada'}
          empty="Sin partidas con estos filtros."
          csvName="por-temporada"
        />
        {notaTemporadas ? <p className="note">{notaTemporadas}</p> : null}
      </Panel>

      {hayVariosModos(porModo) ? (
        <Panel
          title="Por modo"
          hint="Partidas, rondas y rendimiento en cada modo de juego. Las partidas sin resultado no entran en Ganadas."
        >
          <DataTable
            columns={[
              { key: 'modo', label: 'Modo', left: true },
              { key: 'matches', label: 'Partidas' },
              {
                key: 'match_winrate',
                label: 'Ganadas',
                digits: 0,
                suffix: '%',
                help: 'Partidas ganadas sobre las que tienen resultado.',
              },
              { key: 'winrate', label: 'Rondas ganadas', digits: 0, suffix: '%' },
              { key: 'kd', label: 'K/D', digits: 2 },
              { key: 'rating', label: 'Rating', digits: 2 },
            ]}
            rows={porModo}
            initialSort={{ key: 'matches', dir: 'desc' }}
            rowKey={(r) => r.gamemode || 'sin-modo'}
            csvName="por-modo"
          />
        </Panel>
      ) : null}

      {porHora.length ? (
        <Panel
          title="Por hora del día"
          hint={
            filasConPocaMuestra(porHora).length
              ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
              : 'Hora de inicio de la partida, tal como la guardó tu PC.'
          }
        >
          <TablaDeCorte
            filas={porHora}
            columna="Hora"
            etiquetas={FRANJAS}
            rowKey="hour_from"
            csvName="por-hora"
          />
        </Panel>
      ) : null}

      {porDia.length ? (
        <Panel
          title="Por día de la semana"
          hint={
            filasConPocaMuestra(porDia).length
              ? `Ojo: alguna fila tiene menos de ${MUESTRA_CORTE} rondas; la diferencia puede ser varianza.`
              : 'Día en que empezó la partida.'
          }
        >
          <TablaDeCorte
            filas={porDia}
            columna="Día"
            etiquetas={DIAS}
            rowKey="weekday"
            csvName="por-dia"
          />
        </Panel>
      ) : null}

      <Panel
        title="Por número de ronda"
        hint="Si el winrate cae en las rondas finales, el problema es de decisiones bajo presión, no de aim."
      >
        <div style={{ height: 220 }}>
          <ResponsiveContainer>
            <BarChart data={byRound} margin={{ top: 6, right: 12, bottom: 0, left: -18 }}>
              <CartesianGrid stroke="#263041" strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="ronda" {...AXIS} />
              <YAxis domain={[0, 100]} {...AXIS} />
              <Tooltip {...TOOLTIP} formatter={(v, n) => [fmt(v, 0), n]} />
              <RBar dataKey="winrate" name="Rondas ganadas %" fill="#ff8a3d" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <DataTable
          columns={[
            { key: 'ronda', label: 'Ronda', sortable: false },
            { key: 'rounds', label: 'Jugadas' },
            { key: 'winrate', label: 'Ganadas', digits: 0, suffix: '%' },
            { key: 'kpr', label: 'KPR', digits: 2 },
            { key: 'opening_winrate', label: 'Aperturas', digits: 0, suffix: '%' },
            { key: 'kst_pct', label: 'KST', digits: 0, suffix: '%' },
          ]}
          rows={byRound}
          initialSort={{ key: 'ronda', dir: 'asc' }}
          rowKey={(row) => row.ronda}
          csvName="por-numero-de-ronda"
        />
      </Panel>
    </>
  )
}

function PuestoEnElLobby({ data }) {
  const filas = statsDePuesto(data)
  const aviso = avisoPuesto(data)
  return (
    <Panel
      title="Puesto en el lobby"
      hint="Tu rating en cada partida contra el de los demás jugadores, y contra tus compañeros. Empatar con el mejor cuenta como ser el mejor."
    >
      {filas.length ? (
        <div className="kpis">
          {filas.map((fila) => (
            <Stat key={fila.key} label={fila.label} value={pct(fila.pct)} sub={fila.sub} />
          ))}
        </div>
      ) : (
        <p className="note">No hay partidas con otros jugadores con estos filtros.</p>
      )}
      {aviso ? <p className="note">{aviso}</p> : null}
    </Panel>
  )
}

const SIN_PERDIDAS = 'Con estos filtros no hay rondas perdidas.'

// "12 (14%)" sin el n aparte: la columna de al lado ya dice sobre cuantas
const columnaVivo = { key: 'lost_alive', label: 'Vivo', sortable: false }
const columnaPctVivo = {
  key: 'pct',
  label: '% vivo',
  sortable: false,
  help: 'Perdidas contigo vivo al final / rondas perdidas.',
}

const COLUMNAS_PERDIDAS_LADO = [
  { key: 'lado', label: 'Lado', left: true, sortable: false },
  { key: 'lost', label: 'Perdidas', sortable: false },
  columnaVivo,
  {
    ...columnaPctVivo,
    render: (row) => (row.pct === null || row.pct === undefined ? '—' : `${pct(row.pct)}${row.poca ? ' · pocas rondas' : ''}`),
  },
]

const COLUMNAS_PERDIDAS_MAPA = [
  { key: 'map', label: 'Mapa', left: true },
  { key: 'lost', label: 'Perdidas' },
  { key: 'lost_alive', label: 'Vivo' },
  { key: 'pct', label: '% vivo', digits: 0, suffix: '%' },
]

const COLUMNAS_PERDIDAS_RECIENTES = [
  { key: 'played_at', label: 'Partida', left: true, sortable: false, render: (row) => fechaCorta(row.played_at) },
  { key: 'map', label: 'Mapa', left: true, sortable: false },
  { key: 'side', label: 'Lado', left: true, sortable: false, render: (row) => ETIQUETAS_LADO[row.side] || row.side || '—' },
  {
    key: 'number',
    label: 'Ronda',
    sortable: false,
    render: (row) => <Link to={enlaceDeRonda(row)}>Ronda {row.number + 1}</Link>,
  },
]

function PerdidasVivo({ filters }) {
  const { data, error, loading } = useApi('/rounds/lost-alive/', filters)
  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else if (!hayPerdidas(data)) cuerpo = <p className="note">{SIN_PERDIDAS}</p>
  else {
    const lados = filasPorLado(data)
    const mapas = (data.maps || []).map((fila, orden) => ({ ...fila, orden }))
    const poca = (fila) => fila.lost > 0 && fila.lost < MUESTRA_CORTE
    cuerpo = (
      <>
        <DataTable
          columns={COLUMNAS_PERDIDAS_LADO}
          rows={lados}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(row) => row.clave}
          csvName="perdidas-vivo"
        />
        {lados.some((fila) => fila.poca) || mapas.some(poca) ? (
          <p className="note">
            Ojo: alguna fila tiene menos de {MUESTRA_CORTE} rondas perdidas; la diferencia puede ser varianza.
          </p>
        ) : null}
        <h3 style={{ margin: '16px 0 8px' }}>Por mapa</h3>
        <DataTable
          columns={COLUMNAS_PERDIDAS_MAPA}
          rows={mapas}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(row) => `${row.slug}-${row.map_id}`}
          csvName="perdidas-vivo-mapas"
        />
        <h3 style={{ margin: '16px 0 8px' }}>Las más recientes</h3>
        <DataTable
          columns={COLUMNAS_PERDIDAS_RECIENTES}
          rows={(data.recent || []).map((fila, orden) => ({ ...fila, orden }))}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(row) => `${row.match_id}-${row.number}`}
          empty="Ninguna ronda perdida contigo vivo con estos filtros."
        />
      </>
    )
  }
  return (
    <Panel
      title="Rondas perdidas sobreviviendo"
      hint="Rondas que tu equipo perdió contigo vivo al final, sobre todas tus rondas perdidas. En ataque suele ser tiempo agotado o defuse; en defensa, la bomba que entra. No dice si quedarte vivo estuvo bien o mal."
    >
      {cuerpo}
    </Panel>
  )
}
