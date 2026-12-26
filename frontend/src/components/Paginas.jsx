import React from 'react'

/**
 * "Anteriores" y "Siguientes" de una lista por paginas; `onCambio` recibe el offset nuevo.
 *
 * `aria-disabled` y no `disabled`: al llegar al borde con el teclado, un boton
 * deshabilitado suelta el foco al `body` y hay que volver a empezar desde arriba.
 */
export default function Paginas({ offset, total, porPagina, onCambio }) {
  if (total <= porPagina) return null
  const primera = offset === 0
  const ultima = offset + porPagina >= total

  return (
    <div style={{ display: 'flex', gap: 8, marginTop: 12, alignItems: 'center' }}>
      <button
        type="button"
        className="btn small"
        aria-disabled={primera}
        onClick={() => !primera && onCambio(Math.max(0, offset - porPagina))}
      >
        Anteriores
      </button>
      <button
        type="button"
        className="btn small"
        aria-disabled={ultima}
        onClick={() => !ultima && onCambio(offset + porPagina)}
      >
        Siguientes
      </button>
      <span className="note">
        {offset + 1}–{Math.min(offset + porPagina, total)} de {total}
      </span>
    </div>
  )
}
