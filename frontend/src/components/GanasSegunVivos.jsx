import React from 'react'

import { useApi } from '../api.js'
import { hayPocaMuestra, tablas } from '../ganasSegunVivos.js'
import { MUESTRA_CORTE } from '../muestra.js'
import { etiquetaTabla } from '../tablaDesplazable.js'
import { ErrorBox, Loading, Panel, pct } from './ui.jsx'
import { atributosDeRegion, useTablaDesplazable } from './useTablaDesplazable.js'

function Celda({ dato }) {
  if (!dato) {
    return (
      <td>
        <span aria-hidden="true">—</span>
        <span className="solo-lector">sin rondas</span>
      </td>
    )
  }
  return (
    <td className="con-dato">
      {pct(dato.winrate)}
      {dato.poca ? '*' : ''}
      <br />
      <small>
        {dato.rounds}
        <span className="solo-lector">{dato.rounds === 1 ? ' ronda' : ' rondas'}</span>
      </small>
    </td>
  )
}

/** Filas, tus vivos; columnas, los del rival. */
function Matriz({ titulo, columnas, filas }) {
  const [caja, desplazable] = useTablaDesplazable(true)
  return (
    // `minWidth: 0` deja que la caja se achique y se desplace la tabla, no la pagina
    <div style={{ flex: '0 1 auto', minWidth: 0 }}>
      <h3>{titulo}</h3>
      {/* `relative`: los `solo-lector` de las celdas son absolutos y, sin esto, la caja no los
          recorta y a 320 px corren la pagina de costado */}
      <div
        className="matriz-scroll"
        style={{ position: 'relative' }}
        ref={caja}
        {...atributosDeRegion(desplazable, etiquetaTabla(desplazable.titulo || titulo))}
      >
        <table className="matriz">
          <thead>
            <tr>
              <th scope="col">Tus vivos</th>
              {columnas.map((rivales) => (
                <th key={rivales} scope="col">vs {rivales}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filas.map((fila) => (
              <tr key={fila.tuyos}>
                <th scope="row">{fila.tuyos}</th>
                {fila.celdas.map((celda) => (
                  <Celda key={celda.rivales} dato={celda.dato} />
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

/** Panel aparte, con su propia consulta, como `VentajaTirada`. */
export default function GanasSegunVivos({ filters }) {
  const { data, error, loading } = useApi('/duels/by-alive/', filters)
  const lista = tablas(data)

  let cuerpo
  if (error) cuerpo = <ErrorBox error={error} />
  else if (loading && !data) cuerpo = <Loading />
  else if (!lista.length) cuerpo = <p className="note">No hay rondas con ganador con estos filtros.</p>
  else {
    const [total, ...lados] = lista
    cuerpo = (
      <>
        <Matriz {...total} />
        <div style={{ display: 'flex', flexWrap: 'wrap', columnGap: 24 }}>
          {lados.map((lado) => (
            <Matriz key={lado.titulo} {...lado} />
          ))}
        </div>
        <p className="note">
          Haber pasado por una situación no es haberla causado, y una misma ronda cuenta en todas las situaciones por las
          que pasó: las celdas no se suman.
        </p>
        {hayPocaMuestra(lista) ? (
          <p className="note">* Menos de {MUESTRA_CORTE} rondas: puede ser varianza.</p>
        ) : null}
      </>
    )
  }

  return (
    <Panel
      title="Cuánto ganas según los vivos"
      hint="De las rondas que pasaron por cada situación, cuántas ganaste. Debajo de cada porcentaje, cuántas rondas son."
    >
      {cuerpo}
    </Panel>
  )
}
