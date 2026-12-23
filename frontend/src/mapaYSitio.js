/**
 * Panel "Por mapa y sitio" de Tendencias: tus rondas en cada sitio, por lado.
 * Los numeros y la marca de muestra chica salen de `/api/rounds/by-site/`.
 */

/** Una fila por version de mapa, sitio y lado, en el orden de la API (mas rondas primero). */
export function filasMapaYSitio(data) {
  return (data?.rows || []).map((fila) => ({
    ...fila,
    clave: `${fila.slug}-${fila.map_id}-${fila.site}-${fila.side}`,
  }))
}

export function hayMuestraChica(filas) {
  return (filas || []).some((fila) => fila.low_sample)
}
