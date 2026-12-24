/**
 * Todas las filas de una lista paginada (ficha 170), sin React: es lo que baja
 * el CSV de Rondas y Partidas cuando hay mas de una pagina.
 */

/** El tope de `limit` de la API: con mas, el backend lo recorta igual. */
const POR_PEDIDO = 200

/**
 * `pedir(offset, limite)` devuelve la respuesta de la API; `lista` es la clave
 * de sus filas y `clave(fila)` lo que identifica a cada una.
 *
 * Si entra una partida a mitad de camino las paginas se corren y saldrian filas
 * repetidas o de menos: se corta con un aviso, porque un archivo mal armado no
 * se nota hasta que alguien lo suma.
 */
export async function traerTodo(pedir, { lista, clave }) {
  const filas = []
  let total = null
  let pagina
  let igual = true
  do {
    // una detras de otra: del otro lado hay un solo proceso con SQLite
    const respuesta = await pedir(filas.length, POR_PEDIDO)
    igual = total === null || respuesta.total === total
    total = respuesta.total
    pagina = respuesta[lista]
    filas.push(...pagina)
  } while (igual && pagina.length && filas.length < total)

  if (!igual || new Set(filas.map(clave)).size !== total || filas.length !== total) {
    throw new Error('La lista cambió mientras se bajaba. Prueba de nuevo.')
  }
  return filas
}
