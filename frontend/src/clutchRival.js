/**
 * Panel "Rivales que te ganan el 1vX" de Duelos (ficha 172): lo que devuelve
 * `/api/duels/rival-clutches/`.
 */

/** Una fila por tramo (1v1, 1v2, 1v3+) y el total al final; sin intentos, ninguna. */
export function filasPorTramo(data) {
  if (!data?.total?.attempts) return []
  return [...data.by_vs, { ...data.total, label: 'Total', clave: 'total' }].map((fila, orden) => ({
    clave: fila.label,
    ...fila,
    orden,
  }))
}

/** Los rivales con 2 intentos o mas; `orden` conserva el desempate de la API. */
export function filasRivales(data) {
  return (data?.rivals || []).map((fila, orden) => ({ ...fila, orden }))
}

/** Si alguna fila de las dos tablas lleva `*`. */
export function hayPocas(tramos, rivales) {
  return [...tramos, ...rivales].some((fila) => fila.low_sample)
}

/** Cuantos rivales quedan fuera de la lista; `listados` evita decir "otros" sin lista arriba. */
export function notaUnSoloIntento(n, listados = 1) {
  if (!n) return ''
  if (n === 1) return `${listados ? 'Otro' : 'Un'} rival tuvo un solo intento.`
  return `${listados ? 'Otros ' : ''}${n} rivales tuvieron un solo intento.`
}
