import React, { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import { etiquetaTabla } from '../tablaDesplazable.js'
import { atributosDeRegion, useTablaDesplazable } from './useTablaDesplazable.js'

/** Formatea numeros que pueden venir null desde la API. */
export const fmt = (value, digits = 0, suffix = '') =>
  value === null || value === undefined ? '—' : `${Number(value).toFixed(digits)}${suffix}`

export const pct = (value) => fmt(value, 0, '%')
export const ratio = (value) => fmt(value, 2)

export function Stat({ label, value, sub, tone, help }) {
  return (
    <div className={`stat ${tone || ''}`}>
      <div className="label">
        {label}
        {help ? (
          <span className="help" title={help}>
            ?
          </span>
        ) : null}
      </div>
      <div className="value">{value}</div>
      {sub ? <div className="sub">{sub}</div> : null}
    </div>
  )
}

export function Panel({ id, title, hint, children, right }) {
  return (
    <section className="panel" id={id}>
      {title ? (
        <div className="page-head" style={{ marginBottom: hint ? 0 : 12 }}>
          <h2 style={{ margin: 0, fontSize: 15, letterSpacing: '0.6px', color: 'var(--muted)', textTransform: 'uppercase' }}>
            {title}
          </h2>
          {right}
        </div>
      ) : null}
      {hint ? <p className="hint">{hint}</p> : null}
      {children}
    </section>
  )
}

export function SideChip({ side }) {
  if (!side) return <span className="chip">?</span>
  const attack = side === 'Attack'
  return <span className={`chip ${attack ? 'atk' : 'def'}`}>{attack ? 'Ataque' : 'Defensa'}</span>
}

export function ResultChip({ won, children }) {
  if (won === null || won === undefined) return <span className="chip">{children || '—'}</span>
  return <span className={`chip ${won ? 'win' : 'loss'}`}>{children || (won ? 'Ganada' : 'Perdida')}</span>
}

/** Barra horizontal 0-100 que colorea segun el valor. */
export function Bar({ value, max = 100 }) {
  if (value === null || value === undefined) return <span className="dim">—</span>
  const width = Math.max(2, Math.min(100, (value / max) * 100))
  return (
    <div className="bar" title={`${Number(value).toFixed(1)}`}>
      <span style={{ width: `${width}%`, background: winrateColor(value) }} />
    </div>
  )
}

/** Rojo bajo 40%, gris al 50%, verde sobre 60%. */
export function winrateColor(value, low = 35, high = 65) {
  if (value === null || value === undefined) return '#2a3441'
  const clamped = Math.max(low, Math.min(high, value))
  const t = (clamped - low) / (high - low)
  const hue = 0 + t * 130 // 0 rojo -> 130 verde
  const light = 26 + Math.abs(t - 0.5) * 18
  return `hsl(${hue} 62% ${light}%)`
}

/**
 * CSV pensado para Excel en espanol: punto y coma, coma decimal y BOM para que
 * las tildes no salgan rotas. El endpoint /api/export/ hace el CSV estandar,
 * que es el que quiere pandas.
 *
 * Una columna puede traer `csv: (row) => valor` para exportar algo distinto de
 * lo que muestra, o `csv: false` para quedarse fuera del archivo.
 */
const MARCADOR = /^(\d+)-(\d+)$/
const NUMERO_CON_SIGNO = /^[+-]\d+([.,]\d+)?( ?(%|pts))?$/
/**
 * La secuencia de rondas de Partidas ("- G P | G"), con la forma exacta que
 * arma textoDeTira: sus letras no arman ninguna formula. Un nick con las
 * mismas letras pero otra forma ("-G|P") no pasa y lleva el apostrofo.
 */
const TIRA_DE_RONDAS = /^(\| )?[GP-]( (\| )?[GP-])*$/

/**
 * Un texto tal como tiene que quedar para que la planilla lo deje como texto.
 *
 * Excel no pregunta: "3-1" (un record, un marcador) lo abre como el 3 de enero,
 * y lo que empieza con `=`, `+`, `-` o `@` lo evalua como formula. Los nicks,
 * operadores y sitios salen del `.rec`, y el de un replay ajeno no es de
 * confianza. El marcador va con raya (–), que no es separador de fecha, y la
 * formula con un apostrofo adelante, que es como se neutraliza en un CSV. Un
 * numero con signo escrito como texto ("-33 pts") y la secuencia de rondas se
 * dejan como estan.
 */
export function textoParaPlanilla(texto) {
  const marcador = MARCADOR.exec(texto)
  if (marcador) return `${marcador[1]}–${marcador[2]}`
  const conSigno = /^[+-]/.test(texto) && !NUMERO_CON_SIGNO.test(texto) && !TIRA_DE_RONDAS.test(texto)
  return /^[=@\t\r]/.test(texto) || conSigno ? `'${texto}` : texto
}

function celdaCsv(col, row) {
  // lo que devuelve `csv` pasa por lo mismo que el valor de la fila: un numero
  // con punto decimal (9.6) Excel en espanol lo lee como el 9 de junio
  const valor = typeof col.csv === 'function' ? col.csv(row) : row[col.key]
  if (valor === null || valor === undefined) return ''
  if (Array.isArray(valor)) return textoParaPlanilla(valor.join(' / '))
  if (typeof valor === 'boolean') return valor ? 'si' : 'no'
  if (typeof valor === 'number') return String(valor).replace('.', ',')
  return textoParaPlanilla(String(valor))
}

const escaparCsv = (texto) =>
  /[";\r\n]/.test(texto) ? `"${texto.replace(/"/g, '""')}"` : texto

/** El contenido del archivo, separado del acto de bajarlo para poder probarlo. */
export function csvText(columns, rows) {
  const cols = columns.filter((col) => col.csv !== false)
  const lineas = [cols.map((col) => escaparCsv(col.label || col.key)).join(';')]
  for (const row of rows || []) {
    lineas.push(cols.map((col) => escaparCsv(celdaCsv(col, row))).join(';'))
  }
  return lineas.join('\r\n')
}

export function descargarCsv(columns, rows, nombre) {
  const blob = new Blob([`\ufeff${csvText(columns, rows)}`], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const enlace = document.createElement('a')
  enlace.href = url
  // fecha local y no toISOString(): en UTC-4 un archivo bajado a las 21:00 se
  // llamaria con el dia siguiente
  const hoy = new Date()
  const fecha = [hoy.getFullYear(), hoy.getMonth() + 1, hoy.getDate()]
    .map((parte) => String(parte).padStart(2, '0'))
    .join('-')
  enlace.download = `${nombre}-${fecha}.csv`
  document.body.appendChild(enlace)
  enlace.click()
  enlace.remove()
  URL.revokeObjectURL(url)
}

/**
 * El boton de una tabla que muestra una pagina de una lista mas larga:
 * `traerFilas` promete todas las filas, ya ordenadas. Si algo falla no baja un
 * archivo a medias y lo dice al lado; la region del aviso esta siempre, como en
 * `Aviso`. `aria-disabled` y no `disabled`, que suelta el foco del teclado.
 */
function DescargarTodas({ columns, traerFilas, nombre }) {
  const [bajando, setBajando] = useState(false)
  const [falla, setFalla] = useState('')

  const descargar = async () => {
    if (bajando) return
    setBajando(true)
    setFalla('')
    try {
      descargarCsv(columns, await traerFilas(), nombre)
    } catch (error) {
      setFalla(`No se pudo descargar: ${error.message}`)
    } finally {
      setBajando(false)
    }
  }

  return (
    <>
      <span role="status" className="note">
        {falla}
      </span>
      <button
        className="btn small"
        onClick={descargar}
        aria-disabled={bajando}
        title="Baja todas las filas encontradas, no solo esta página, para abrirlas en Excel"
      >
        {bajando ? 'Descargando…' : 'Descargar CSV'}
      </button>
    </>
  )
}

/**
 * Tabla ordenable. `columns` = [{ key, label, render?, digits?, suffix?, help?, align? }]
 *
 * Con `csvName` aparece el boton de descarga, que exporta exactamente lo que se
 * ve: las mismas columnas, en el orden en que estan ordenadas. Si `rows` es una
 * pagina de algo mas largo, `csvTodas` promete las filas de todas las paginas y
 * el archivo las trae enteras, con ese mismo orden.
 *
 * La cabecera que ordena es un boton dentro del `th` y no el `th` con un
 * onClick: asi se llega con Tab, se aprieta con Enter o Espacio y el lector de
 * pantalla la anuncia como boton. El orden vigente va en `aria-sort`.
 */
/**
 * Orden de la tabla. Los nulos van siempre al final, en las dos direcciones: un
 * "sin datos" no es ni el mejor ni el peor, y verlos arriba al invertir el
 * orden es lo que hace desconfiar de una tabla.
 */
export function ordenarFilas(rows, sort) {
  const copia = [...(rows || [])]
  copia.sort((a, b) => {
    const av = a[sort.key]
    const bv = b[sort.key]
    const aNull = av === null || av === undefined
    const bNull = bv === null || bv === undefined
    if (aNull && bNull) return 0
    if (aNull) return 1
    if (bNull) return -1
    if (typeof av === 'string' || typeof bv === 'string') {
      return sort.dir === 'asc'
        ? String(av).localeCompare(String(bv))
        : String(bv).localeCompare(String(av))
    }
    return sort.dir === 'asc' ? av - bv : bv - av
  })
  return copia
}

/**
 * Tabla ordenable. Toda columna lleva `label`: es lo que lee un lector de
 * pantalla en cada celda y la cabecera del CSV. Una columna que no necesita
 * titulo a la vista (la de los botones Copiar) trae `soloLector: true`.
 */
export function DataTable({
  columns,
  rows,
  initialSort,
  rowKey,
  rowClass,
  csvName,
  csvTodas,
  empty = 'Sin datos.',
}) {
  const [sort, setSort] = useState(initialSort || { key: columns[0].key, dir: 'desc' })

  const sorted = useMemo(() => ordenarFilas(rows, sort), [rows, sort])
  const hayFilas = !!rows && rows.length > 0
  // casi todas las llamadas pasan `columns` en linea (un arreglo nuevo por
  // render): la medicion se rehace solo cuando aparecen filas
  const [caja, desplazable] = useTablaDesplazable(hayFilas)

  if (!hayFilas) return <p className="note">{empty}</p>

  const toggle = (key) =>
    setSort((current) =>
      current.key === key ? { key, dir: current.dir === 'asc' ? 'desc' : 'asc' } : { key, dir: 'desc' },
    )

  const region = atributosDeRegion(desplazable, etiquetaTabla(desplazable.titulo, columns))

  return (
    <div className="table-wrap" ref={caja} {...region}>
      {csvName ? (
        <div className="table-tools">
          {csvTodas ? (
            <DescargarTodas
              columns={columns}
              traerFilas={async () => ordenarFilas(await csvTodas(), sort)}
              nombre={csvName}
            />
          ) : (
            <button
              className="btn small"
              onClick={() => descargarCsv(columns, sorted, csvName)}
              title="Baja esta tabla tal como se ve, para abrirla en Excel"
            >
              Descargar CSV
            </button>
          )}
        </div>
      ) : null}
      <table>
        <thead>
          <tr>
            {columns.map((col) => {
              const ordenada = sort.key === col.key
              const flecha = ordenada ? (
                <span className="arrow" aria-hidden="true">
                  {' '}
                  {sort.dir === 'asc' ? '↑' : '↓'}
                </span>
              ) : null
              if (col.sortable === false) {
                return (
                  <th key={col.key} className={`plain ${col.left ? 'left' : ''}`.trim()} title={col.help}>
                    {col.soloLector ? <span className="solo-lector">{col.label}</span> : col.label}
                  </th>
                )
              }
              return (
                <th
                  key={col.key}
                  className={`orden ${col.left ? 'left' : ''}`.trim()}
                  aria-sort={ordenada ? (sort.dir === 'asc' ? 'ascending' : 'descending') : undefined}
                >
                  {/* la ayuda va en el boton: ahi la lee tambien quien llega con el teclado */}
                  <button type="button" className="th-orden" onClick={() => toggle(col.key)} title={col.help}>
                    {col.label}
                    {flecha}
                  </button>
                </th>
              )
            })}
          </tr>
        </thead>
        <tbody>
          {sorted.map((row, i) => (
            <tr key={rowKey ? rowKey(row) : i} className={rowClass ? rowClass(row) : ''}>
              {columns.map((col) => (
                <td
                  key={col.key}
                  className={[col.dim ? 'dim' : '', col.left ? 'left' : '', col.wrap ? 'wrap' : '']
                    .join(' ')
                    .trim()}
                >
                  {col.render
                    ? col.render(row)
                    : col.digits !== undefined
                      ? fmt(row[col.key], col.digits, col.suffix || '')
                      : (row[col.key] ?? '—')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function Loading({ children = 'Cargando...' }) {
  return <p className="loading">{children}</p>
}

/**
 * El aviso de una accion de la pagina (guardar, hacer una copia): `flash` es
 * `{ ok, text }` o null. Lo que salio bien va en una region `status` y lo que
 * fallo en una `alert`, y las dos estan siempre: un lector de pantalla anuncia
 * lo que cambia dentro de una region que ya existia, y una que aparece con el
 * texto adentro puede quedar en silencio.
 */
export function Aviso({ flash }) {
  return (
    <>
      <div role="status">{flash?.ok ? <div className="flash">{flash.text}</div> : null}</div>
      <div role="alert">{flash && !flash.ok ? <div className="flash bad">{flash.text}</div> : null}</div>
    </>
  )
}

export function ErrorBox({ error }) {
  if (!error) return null
  return (
    <div className="error" role="alert">
      <b>No pude leer la API.</b> {String(error)}
      <br />
      <span className="note">Revisa que Django esté corriendo.</span>
    </div>
  )
}

/** Un enlace a algo que no esta en la base: no es la API caida, y no hay que culparla. */
export function NoExiste({ titulo, a, texto }) {
  return (
    <div className="empty-state">
      <h2>{titulo}</h2>
      <Link className="btn" to={a}>
        {texto}
      </Link>
    </div>
  )
}

/**
 * Pagina sin rondas por culpa de los filtros: la barra se queda para poder
 * apretar Limpiar. Recibe la barra armada porque cada pagina la configura distinto.
 */
export function SinRondasFiltradas({
  titulo,
  filtros,
  subtitulo = '0 rondas con estos filtros',
  nota = 'Ninguna ronda con estos filtros. Cambia alguno o usa Limpiar.',
}) {
  return (
    <>
      <div className="page-head">
        <div>
          <h1>{titulo}</h1>
          <p>{subtitulo}</p>
        </div>
      </div>
      {filtros}
      <p className="note">{nota}</p>
    </>
  )
}

export function EmptyState({ onImport, importing }) {
  return (
    <div className="empty-state">
      <h1>Todavía no hay replays importados</h1>
      <p>
        La app lee tus partidas de <code>MatchReplay</code>, la carpeta donde Siege guarda los
        replays. Se detecta sola; si usas otra, la cambias en <Link to="/ajustes">Ajustes</Link>.
        Con la importación automática prendida, cada partida nueva entra sola al terminar.
      </p>
      {onImport ? (
        <button className="btn primary" onClick={onImport} disabled={importing}>
          {importing ? 'Importando...' : 'Importar replays'}
        </button>
      ) : null}
    </div>
  )
}
