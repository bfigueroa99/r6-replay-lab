import React, { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

import { Panel } from '../components/ui.jsx'
import { GLOSARIO, entradaDe } from '../glosario.js'

/**
 * Glosario (ficha 156): los terminos de juego que la app usa sin explicar.
 * Se llega desde el «¿Qué es?» de las tarjetas del Resumen, del panel Aperturas que pesan y del
 * detalle de partida, y desde Ajustes.
 */
export default function Glosario() {
  const { hash, key: navegacion } = useLocation()

  // React Router no lleva a un `#ancla` por su cuenta. El foco va al termino
  // ademas del scroll: el lector de pantalla tiene que empezar a leer ahi.
  // `navegacion` vuelve a correrlo si se repite el mismo enlace. El hash no se
  // decodifica: los ids son `[a-z-]+`, y un `#%E0` haria lanzar a
  // decodeURIComponent y dejaria la pagina en blanco.
  useEffect(() => {
    const entrada = entradaDe(hash.slice(1))
    if (!entrada) return
    const termino = document.getElementById(entrada.id)
    termino?.scrollIntoView({ block: 'center' })
    termino?.focus({ preventScroll: true })
  }, [hash, navegacion])

  return (
    <>
      <div className="page-head">
        <div>
          <h1>Glosario</h1>
          <p>Las definiciones completas, con cada caso borde, están en docs/metricas.md.</p>
        </div>
      </div>

      <Panel>
        <dl>
          {GLOSARIO.map(({ id, termino, definicion }) => (
            <React.Fragment key={id}>
              <dt id={id} tabIndex={-1}>
                {termino}
              </dt>
              <dd>{definicion}</dd>
            </React.Fragment>
          ))}
        </dl>
      </Panel>
    </>
  )
}
