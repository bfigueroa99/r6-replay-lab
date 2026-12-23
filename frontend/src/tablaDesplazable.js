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
 * en orden de documento (`{ nivel: 'H2' | 'H3', texto }`): el mas cercano. Si
 * es el `h3` de esa tabla, lleva delante el `h2` del panel, porque dos paneles
 * de la misma pagina pueden repetir un `h3` («Por estado exacto» en Duelos) y
 * dos regiones no deben llamarse igual.
 */
export function tituloCercano(encabezados) {
  const llenos = (encabezados || [])
    .map((e) => ({ nivel: e.nivel, texto: (e.texto || '').trim() }))
    .filter((e) => e.texto)
  if (!llenos.length) return null
  const ultimo = llenos[llenos.length - 1]
  if (ultimo.nivel !== 'H3') return ultimo.texto
  const panel = llenos.filter((e) => e.nivel === 'H2').pop()
  return panel ? `${panel.texto}, ${ultimo.texto}` : ultimo.texto
}
