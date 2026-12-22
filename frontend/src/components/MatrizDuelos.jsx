import React, { useState } from 'react'

import { celda, matrizDeDuelos } from '../matrizDuelos.js'
import { etiquetaTabla } from '../tablaDesplazable.js'
import { atributosDeRegion, useTablaDesplazable } from './useTablaDesplazable.js'

/** Una tabla de la matriz: filas el que mata, columnas el que muere. */
function Tabla({ titulo, matriz, direccion, filas, columnas }) {
  // la matriz crece con los jugadores: a 390 px desborda y necesita teclado
  const [caja, desplazable] = useTablaDesplazable(true)
  return (
    <>
      <h3>{titulo}</h3>
      <div className="matriz-scroll" ref={caja} {...atributosDeRegion(desplazable, etiquetaTabla(desplazable.titulo || titulo))}>
        <table className="matriz">
          <thead>
            <tr>
              <th scope="col">
                <span className="solo-lector">Mató / murió</span>
              </th>
              {columnas.map((victima) => (
                <th key={victima} scope="col">{victima}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filas.map((autor) => (
              <tr key={autor}>
                <th scope="row">{autor}</th>
                {columnas.map((victima) => {
                  const { bajas, headshots } = celda(matriz, direccion, autor, victima)
                  return (
                    <td
                      key={victima}
                      className={bajas ? 'con-dato' : ''}
                      title={`${autor} mató a ${victima} ${bajas} ${bajas === 1 ? 'vez' : 'veces'}`}
                    >
                      {bajas || '·'}
                      {headshots ? <small> ({headshots} HS)</small> : null}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}

export default function MatrizDuelos({ rounds, miEquipo }) {
  const [soloAperturas, setSoloAperturas] = useState(false)
  const matriz = matrizDeDuelos(rounds, { soloAperturas, miEquipo })

  return (
    <>
      <div className="round-tabs">
        {[
          [false, 'Todas'],
          [true, 'Solo aperturas'],
        ].map(([valor, etiqueta]) => (
          <button
            key={etiqueta}
            className={`round-tab ${soloAperturas === valor ? 'active' : ''}`}
            onClick={() => setSoloAperturas(valor)}
          >
            <span className="n">{etiqueta}</span>
          </button>
        ))}
      </div>
      {matriz.total === 0 ? (
        <p className="note">Esta partida no registró bajas entre equipos.</p>
      ) : (
        <>
          <Tabla
            titulo="Tu equipo contra el rival"
            matriz={matriz}
            direccion="aFavor"
            filas={matriz.mios}
            columnas={matriz.rivales}
          />
          <Tabla
            titulo="El rival contra tu equipo"
            matriz={matriz}
            direccion="enContra"
            filas={matriz.rivales}
            columnas={matriz.mios}
          />
        </>
      )}
    </>
  )
}
