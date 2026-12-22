import { useLayoutEffect, useRef, useState } from 'react'

import { desborda, tituloCercano } from '../tablaDesplazable.js'

/** Los `h2` y `h3` del panel que vienen antes de `el`. */
function encabezadosAntes(el) {
  const panel = el.closest('section.panel')
  if (!panel) return []
  return [...panel.querySelectorAll('h2, h3')]
    .filter((h) => h.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING)
    .map((h) => ({ nivel: h.tagName, texto: h.textContent }))
}

/**
 * Mide si un contenedor con scroll horizontal desborda (ficha 152). Devuelve
 * el `ref` para el contenedor y `{ desborda, titulo }`: con desborde, quien lo
 * usa le da `tabIndex`, `role="region"` y nombre. Lo comparten `DataTable`, la
 * matriz de duelos y la tabla de Comparar.
 *
 * `clave` es lo que obliga a volver a montar la medicion (en `DataTable`, que
 * aparezcan filas); lo demas lo ve el observador, que mira la caja y la tabla.
 */
export function useTablaDesplazable(clave) {
  const caja = useRef(null)
  const [estado, setEstado] = useState({ desborda: false, titulo: null })

  useLayoutEffect(() => {
    const el = caja.current
    if (!el) return undefined
    const medir = () =>
      setEstado((antes) => {
        const ahora = {
          // con el foco adentro no se le quita la parada: el foco caeria al body
          desborda: desborda(el) || (antes.desborda && document.activeElement === el),
          titulo: tituloCercano(encabezadosAntes(el)),
        }
        return antes.desborda === ahora.desborda && antes.titulo === ahora.titulo ? antes : ahora
      })
    medir()
    // la parada que se conservo por tener el foco se suelta al salir
    el.addEventListener('blur', medir)
    if (typeof ResizeObserver === 'undefined') return () => el.removeEventListener('blur', medir)
    const observador = new ResizeObserver(medir)
    observador.observe(el)
    const tabla = el.querySelector('table')
    if (tabla) observador.observe(tabla)
    return () => {
      el.removeEventListener('blur', medir)
      observador.disconnect()
    }
  }, [clave])

  return [caja, estado]
}

/** Atributos del contenedor: solo cuando desborda, para no sumar paradas de Tab. */
export function atributosDeRegion(estado, etiqueta) {
  return estado.desborda ? { tabIndex: 0, role: 'region', 'aria-label': etiqueta } : {}
}
