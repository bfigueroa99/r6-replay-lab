import React, { Suspense, lazy } from 'react'
import { Link } from 'react-router-dom'

import { useApi } from '../api.js'
import { filasDeAperturasConTrade } from '../aperturasTrade.js'
import { filasDeRecords } from '../records.js'
import { rondasConMultikill, textoMultikills } from '../multikills.js'
import Delta from '../components/Delta.jsx'
import Filters from '../components/Filters.jsx'
import { estadoDeForma, filasDeForma } from '../formaHistorial.js'
import { hayFiltros } from '../tipoPartida.js'
import { textoRachaActual } from '../rachas.js'
import { textoRondas } from '../rondasGanadas.js'
import { filasDeSerie, notaTendencia } from '../tendenciaPorPartida.js'
import {
  Bar,
  DataTable,
  EmptyState,
  ErrorBox,
  Loading,
  Panel,
  fmt,
  pct,
  ratio,
} from '../components/ui.jsx'
import { REFERENCIAS_INICIO, UMBRAL_INICIO, tonoKpi } from '../tonoKpi.js'

const REF_PCT = REFERENCIAS_INICIO.pct
const REF_KD = REFERENCIAS_INICIO.kd
const REF_KPR = REFERENCIAS_INICIO.kpr
const REF_SIN_TRADE = REFERENCIAS_INICIO.sinTrade

// recharts son casi 400 kB y esta pantalla se ve completa sin el grafico: se
// carga aparte para que el Resumen pinte antes.
const EvolucionChart = lazy(() => import('../components/EvolucionChart.jsx'))

const METRICAS_EVOLUCION = [
  { key: 'winrate', name: 'Rondas ganadas %', color: '#ff8a3d', eje: 'izq', digitos: 0 },
  { key: 'kpr', name: 'KPR', color: '#4aa8ff', eje: 'der', digitos: 2, dash: '4 3' },
]

export default function Dashboard({ filters, setFilters, runImport, importing }) {
  const overview = useApi('/overview/', filters)
  const coach = useApi('/coach/', filters)
  const trends = useApi('/trends/', { ...filters, limit: 25 })

  if (overview.error) return <ErrorBox error={overview.error} />
  if (overview.loading && !overview.data) return <Loading />

  const total = overview.data?.overall
  // con filtros puestos y 0 rondas la base no esta vacia: el EmptyState
  // escondia la barra y no habia forma de apretar Limpiar. Se mira tambien
  // los filtros que devolvio la API: al limpiar, la respuesta filtrada de 0
  // rondas sigue en pantalla hasta que llega la nueva, y pintar el EmptyState
  // en ese instante volvia a montar la barra
  const vacio = !total || !total.rounds
  if (vacio && !hayFiltros(filters) && !hayFiltros(overview.data?.filters)) {
    return <EmptyState onImport={runImport} importing={importing} />
  }

  const { attack, defense, recent_form: form, data_health: health } = overview.data
  const racha = textoRachaActual(overview.data.matches_summary?.current_streak)
  const records = filasDeRecords(overview.data.records)
  const topInsights = (coach.data?.insights || []).filter((i) => i.severity !== 'positivo').slice(0, 3)
  const series = filasDeSerie(trends.data?.by_match)

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Resumen</h1>
          <p>
            {vacio ? '0 rondas con estos filtros' : `${total.matches} partidas · ${total.rounds} rondas analizadas`}
          </p>
        </div>
      </div>

      <Filters value={filters} onChange={setFilters} />

      {/* un solo arbol para los dos casos: la barra no se vuelve a montar al
          pasar por 0 rondas y no pierde el rango de fechas abierto */}
      {vacio ? (
        <p className="note">Ninguna ronda con estos filtros. Cambia alguno o usa Limpiar.</p>
      ) : (
      <>

      <div className="kpis kpis-9" style={{ marginBottom: 18 }}>
        <Stat3 label="Rondas ganadas" value={pct(total.winrate)} sub={textoRondas(total)} value_={total.winrate} referencia={REF_PCT} />
        <Stat3 label="K/D" value={ratio(total.kd)} sub={`${total.kills} bajas · ${total.deaths} muertes`} value_={total.kd === null ? null : total.kd * 50} referencia={REF_KD} />
        <Stat3 label="Kills por ronda" value={ratio(total.kpr)} sub="referencia sólida: 0.8" value_={total.kpr === null ? null : total.kpr * 60} referencia={REF_KPR} />
        <Stat3 label="Headshots" value={pct(total.hs_pct)} sub={`${total.headshots} de ${total.kills}`} value_={total.hs_pct} referencia={REF_PCT} />
        <Stat3
          label="Duelos de apertura"
          value={pct(total.opening_winrate)}
          sub={`${total.opening_kills}-${total.opening_deaths} en ${total.opening_duels} duelos`}
          value_={total.opening_winrate}
          referencia={REF_PCT}
          glosario="apertura"
        />
        <Stat3 label="KST" value={pct(total.kst_pct)} sub="rondas donde aportas algo" value_={total.kst_pct} referencia={REF_PCT} glosario="kst" />
        <Stat3 label="Sobrevives" value={pct(total.survival_pct)} sub={`${total.survived} rondas`} value_={total.survival_pct} referencia={REF_PCT} />
        <Stat3
          label="Multikills"
          value={String(rondasConMultikill(total))}
          sub={`${textoMultikills(total) || 'ninguna'} · ${pct(total.multikill_pct)} de tus rondas`}
          value_={null}
        />
        <Stat3
          label="Muertes sin trade"
          value={pct(total.untraded_death_pct)}
          sub={`${total.untraded_deaths} de ${total.deaths}`}
          value_={total.untraded_death_pct === null ? null : 100 - total.untraded_death_pct}
          referencia={REF_SIN_TRADE}
          glosario="sin-trade"
        />
      </div>

      <Panel
        title="Aperturas que pesan"
        hint="Si tu apertura sobrevivió al trade y si tu equipo vengó la que perdiste."
        right={
          // las dos entradas van pegadas en el glosario: un enlace alcanza (ficha 156)
          <Link className="note" to="/glosario#ganada-devuelta" aria-label="Qué es una apertura devuelta o vengada">
            ¿Qué es?
          </Link>
        }
      >
        <DataTable
          columns={[
            { key: 'label', label: 'Apertura', sortable: false, left: true },
            { key: 'rondas', label: 'Rondas', render: (row) => (row.rondas === null ? '—' : row.rondas) },
            {
              key: 'winrate',
              label: 'Ganadas',
              render: (row) =>
                row.winrate === null ? (
                  '—'
                ) : (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, justifyContent: 'flex-end' }}>
                    <Bar value={row.winrate} />
                    <span style={{ minWidth: 38 }}>{pct(row.winrate)}</span>
                  </div>
                ),
            },
          ]}
          rows={filasDeAperturasConTrade(total)}
          initialSort={{ key: 'orden', dir: 'asc' }}
          rowKey={(row) => row.key}
        />
      </Panel>

      {overview.data.matches_summary ? <ResumenPartidas s={overview.data.matches_summary} /> : null}

      <div className="grid cols-2">
        <Panel title="Ataque vs defensa">
          <DataTable
            columns={[
              { key: 'name', label: 'Lado', sortable: false },
              { key: 'rounds', label: 'Rondas' },
              {
                key: 'winrate',
                label: 'Ganadas',
                render: (row) => (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, justifyContent: 'flex-end' }}>
                    <Bar value={row.winrate} />
                    <span style={{ minWidth: 38 }}>{pct(row.winrate)}</span>
                  </div>
                ),
              },
              { key: 'kd', label: 'K/D', digits: 2 },
              { key: 'kpr', label: 'KPR', digits: 2 },
              { key: 'opening_winrate', label: 'Aperturas', digits: 0, suffix: '%' },
              {
                key: 'avg_death_elapsed',
                label: 'Mueres a los',
                render: (row) => (row.avg_death_elapsed ? `${Math.round(row.avg_death_elapsed)}s` : '—'),
              },
            ]}
            rows={[
              { name: 'Ataque', ...attack },
              { name: 'Defensa', ...defense },
            ]}
            initialSort={{ key: 'rounds', dir: 'desc' }}
            rowKey={(row) => row.name}
          />
        </Panel>

        <Panel title="Últimas partidas" right={<Link className="btn small" to="/partidas">Ver todas</Link>}>
          {racha && <p className="note racha-actual" style={{ margin: '0 0 8px' }}>{racha}</p>}
          <div className="form-row" style={{ marginBottom: 12 }}>
            {form.map((match) => (
              <Link
                key={match.id}
                to={`/partidas/${match.id}`}
                className={`form-dot ${match.won === null ? 'draw' : match.won ? 'win' : 'loss'}`}
                title={`${match.map} ${match.score} · ${match.kills}/${match.deaths} · ${match.played_at.slice(0, 16).replace('T', ' ')}`}
              >
                {match.won === null ? '=' : match.won ? 'V' : 'D'}
              </Link>
            ))}
          </div>
          <DataTable
            columns={[
              {
                key: 'map',
                label: 'Mapa',
                render: (row) => <Link to={`/partidas/${row.id}`}>{row.map}</Link>,
              },
              { key: 'score', label: 'Marcador', sortable: false },
              { key: 'kills', label: 'K' },
              { key: 'deaths', label: 'D' },
              { key: 'kd', label: 'K/D', digits: 2 },
              { key: 'rating', label: 'Rating', digits: 2, help: 'Aporte por ronda comparado con tu propio promedio: 1.00 es tu ronda típica.' },
              {
                key: 'played_at',
                label: 'Cuando',
                render: (row) => row.played_at.slice(5, 16).replace('T', ' '),
                dim: true,
              },
            ]}
            rows={form}
            initialSort={{ key: 'played_at', dir: 'desc' }}
            rowKey={(row) => row.id}
          />
        </Panel>
      </div>

      <PanelForma filters={filters} />

      {records.length ? (
        <Panel
          title="Tus récords"
          hint="Tus mejores marcas con los filtros activos. Si igualas una, cuenta la más reciente."
        >
          <DataTable
            columns={[
              { key: 'etiqueta', label: 'Récord', sortable: false, left: true },
              { key: 'valor', label: 'Marca', sortable: false, left: true },
              {
                key: 'detalle',
                label: 'Dónde',
                sortable: false,
                left: true,
                render: (row) => (row.href ? <Link to={row.href}>{row.detalle}</Link> : row.detalle),
              },
            ]}
            rows={records}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => row.clave}
          />
        </Panel>
      ) : null}

      {series.length > 2 ? (
        <Panel title="Evolución por partida" hint="Rondas ganadas y kills por ronda, en orden cronológico.">
          <Suspense fallback={<Loading>Cargando gráfico...</Loading>}>
            <EvolucionChart series={series} metricas={METRICAS_EVOLUCION} />
          </Suspense>
          <p className="note">{notaTendencia(series, trends.data.match_window)}</p>
        </Panel>
      ) : null}

      {topInsights.length ? (
        <Panel title="Lo que hay que corregir" right={<Link className="btn small" to="/coach">Ver todo el análisis</Link>}>
          {topInsights.map((insight) => (
            <div key={insight.key} className={`insight ${insight.severity}`}>
              <h3>{insight.title}</h3>
              <p>{insight.detail}</p>
              <div className="action">{insight.action}</div>
            </div>
          ))}
        </Panel>
      ) : null}

      {health ? (
        <Panel title="Qué tan completa está la data" hint="Lo que el formato .rec entrega y lo que hay que inferir.">
          <ul className="note" style={{ margin: 0, paddingLeft: 18 }}>
            <li>{health.rounds} rondas tuyas importadas de {health.matches} partidas.</li>
            <li>
              {health.rounds_uncertain_win_condition} rondas donde la condición de victoria se
              infiere (el replay ya no expone los eventos del defuser).
            </li>
            <li>{health.rounds_possible_plant} rondas con plant probable según el reloj.</li>
            <li>
              Trades calculados con una ventana de <b>{fmt(health.trade_window, 0)}s</b>. Se cambia
              en el <code>.env</code> con <code>TRADE_WINDOW_SECONDS</code>, y después hay que
              correr <code>manage.py recompute</code>.
            </li>
            {health.rounds_without_site ? <li>{health.rounds_without_site} rondas sin sitio detectado.</li> : null}
            {!health.assists_available ? (
              <li>Asistencias no disponibles en esta versión del juego.</li>
            ) : null}
          </ul>
        </Panel>
      ) : null}
      </>
      )}
    </>
  )
}

/** Tus ultimas 10 partidas contra todo tu historial anterior, con su banda de ruido. */
function PanelForma({ filters }) {
  // request propia: si falla, el resto del Resumen sigue en pie
  const forma = useApi('/compare/', { ...filters, by: 'matches', n: 10, against: 'rest' })
  if (forma.error) return <ErrorBox error={forma.error} />
  if (!forma.data) return <Loading>Comparando tu forma...</Loading>
  const estado = estadoDeForma(forma.data)
  if (estado === 'sin-datos') return null
  const { current, previous } = forma.data
  return (
    <Panel
      title="Tu forma contra tu historial"
      hint={
        'Tus últimas 10 partidas contra todas las anteriores, con tus filtros salvo fecha y ' +
        'sesión (con esos, las 10 no son las de arriba). Si el cambio no pasa la banda de ' +
        'ruido, no es un cambio.'
      }
    >
      {estado === 'sin-resto' ? (
        <p className="note">Todavía no hay historial para comparar: hacen falta más de 10 partidas.</p>
      ) : (
        <>
          {estado === 'poca-muestra' ? (
            <p className="note">
              Muestra chica: los números están, pero no alcanzan para decir que algo cambió.
            </p>
          ) : null}
          <DataTable
            columns={[
              { key: 'label', label: 'Métrica', sortable: false, left: true },
              {
                key: 'previous',
                label: previous.label,
                sortable: false,
                render: (row) => fmt(row.previous, row.suffix === '' ? 2 : 0, row.suffix),
              },
              {
                key: 'current',
                label: current.label,
                sortable: false,
                render: (row) => fmt(row.current, row.suffix === '' ? 2 : 0, row.suffix),
              },
              { key: 'delta', label: 'Cambio', sortable: false, render: (row) => <Delta metric={row} /> },
              {
                key: 'noise',
                label: 'Ruido',
                sortable: false,
                help: 'Error estándar de la diferencia: el tamaño típico de un cambio que no significa nada.',
                render: (row) => (row.noise === null ? <span className="dim">—</span> : `±${fmt(row.noise, 1)}`),
                dim: true,
              },
            ]}
            rows={filasDeForma(forma.data)}
            initialSort={{ key: 'orden', dir: 'asc' }}
            rowKey={(row) => row.key}
          />
        </>
      )}
    </Panel>
  )
}

/** Fila de partidas: ganadas, rondas por partida y mejor y peor mapa. */
function ResumenPartidas({ s }) {
  const sinResultado = s.matches_undecided > 0 ? ` · ${s.matches_undecided} sin resultado` : ''
  const subMapa = (m) => {
    if (m) return `${pct(m.winrate)} en ${m.matches} partidas`
    return s.best_map ? 'Ningún mapa por debajo' : `Ningún mapa con ${s.min_matches_map}+ partidas`
  }
  return (
    <div className="kpis" style={{ marginBottom: 18 }}>
      <Stat3
        label="Partidas ganadas"
        value={pct(s.match_winrate)}
        sub={`${s.matches_won} de ${s.matches_decided}${sinResultado}`}
        value_={s.match_winrate}
        referencia={REF_PCT}
      />
      <Stat3
        label="Rondas por partida"
        value={fmt(s.rounds_per_match, 1)}
        sub={`${s.rounds} rondas en ${s.matches} ${s.matches === 1 ? 'partida' : 'partidas'}`}
        value_={null}
      />
      <Stat3 label="Mejor mapa" value={s.best_map?.map ?? '—'} sub={subMapa(s.best_map)} value_={null} />
      <Stat3 label="Peor mapa" value={s.worst_map?.map ?? '—'} sub={subMapa(s.worst_map)} value_={null} />
    </div>
  )
}

/**
 * Tarjeta KPI con color segun el valor normalizado a 0-100. Con color lleva
 * tambien la marca y la referencia (en la unidad de la tarjeta), para que no
 * dependa solo del color.
 */
function Stat3({ label, value, sub, value_, referencia, glosario }) {
  const { tono, marca } = tonoKpi(value_, UMBRAL_INICIO)
  return (
    <div className={`stat ${tono}`} title={marca ? referencia : undefined}>
      <div className="label">{label}</div>
      <div className="value">
        {value}
        {marca ? (
          <>
            <span aria-hidden="true"> {marca}</span>
            <span className="solo-lector"> ({referencia})</span>
          </>
        ) : null}
      </div>
      {sub ? <div className="sub">{sub}</div> : null}
      {glosario ? (
        <Link className="note" to={`/glosario#${glosario}`} aria-label={`Qué es ${label}`}>
          ¿Qué es?
        </Link>
      ) : null}
    </div>
  )
}
