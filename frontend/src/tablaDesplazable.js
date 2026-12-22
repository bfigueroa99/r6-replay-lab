/**
 * Tablas que no entran en la pantalla (ficha 152, WCAG 2.1.1). Un contenedor
 * con scroll horizontal tiene que poder enfocarse para moverlo con las
 * flechas, pero solo cuando desborda: hacer enfocables las tablas que entran
 * sumaria una parada de Tab por tabla sin nada que desplazar.
 */

/**
 * Si el contenido es mas ancho que la caja. El +1 absorbe el redondeo de
 * subpixeles, que con anchos fraccionarios da un desborde fantasma de 1 px.
 */
export function desborda(el) {
  return !!el && el.scrollWidth > el.clientWidth + 1
}

/**
 * Nombre de la region para el lector de pantalla: el titulo del panel, o las
 * dos primeras columnas si la tabla no esta en un panel con titulo.
 */
export function etiquetaTabla(titulo, columnas) {
  const limpio = (titulo || '').trim()
  if (limpio) return `Tabla: ${limpio}`
  const nombres = (columnas || [])
    .slice(0, 2)
    .map((c) => c.label)
    .filter(Boolean)
  return nombres.length ? `Tabla: ${nombres.join(', ')}` : 'Tabla'
}

/**
 * Titulo de una tabla a partir de los encabezados del panel que la preceden,
 * en orden de documento: el mas cercano (el `h3` de esa tabla, o el `h2` del
 * panel si no tiene uno propio). Asi dos tablas del mismo panel no quedan con
 * el mismo nombre.
 */
export function tituloCercano(encabezados) {
  const llenos = (encabezados || []).map((t) => (t || '').trim()).filter(Boolean)
  return llenos.length ? llenos[llenos.length - 1] : null
}
