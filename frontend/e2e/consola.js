/**
 * Recolecta los errores de consola y las excepciones de una pagina.
 *
 * Esto es el corazon del e2e y no un extra. El item #17 del roadmap dejo la
 * leccion escrita: al sacar el grafico del Resumen se fue tambien un import que
 * el panel de salud seguia usando, **el build no dijo nada y los tests tampoco**
 * (era un error de runtime en una pagina que ningun test renderiza) y lo mostro
 * la consola del navegador. Esta funcion es esa consola, automatizada.
 */
export function vigilarConsola(page) {
  const errores = []
  page.on('console', (mensaje) => {
    if (mensaje.type() === 'error') errores.push(mensaje.text())
  })
  page.on('pageerror', (error) => errores.push(`pageerror: ${error.message}`))
  // Un `page.goto` con requests del documento anterior en vuelo las corta con
  // `net::ERR_ABORTED`: eso lo hizo la prueba al irse, no la app (la QA de la
  // 138 vio caer un e2e asi con el contenedor cargado). Chromium emite la
  // request del documento nuevo antes de cortar el viejo, y el viejo sigue
  // pidiendo cosas hasta que el nuevo se confirma (`framenavigated`): las
  // requests que nacen en ese tramo tambien son del documento que se va. Un
  // ERR_ABORTED de una request nacida antes de la ultima navegacion, o durante
  // una navegacion en camino, no se anota. Un cambio de ruta de React Router no
  // es navegacion: lo que aborte la app sola sigue contando, como cualquier
  // otra falla.
  let navegacion = 0
  let enCamino = false
  let destino = null
  const nacio = new WeakMap()
  page.on('request', (request) => {
    if (request.isNavigationRequest() && request.frame() === page.mainFrame()) {
      navegacion += 1
      enCamino = true
      destino = request.url()
    } else {
      nacio.set(request, { navegacion, enCamino })
    }
  })
  // un `replace` de React Router en el documento viejo tambien dispara
  // `framenavigated`: solo cierra el tramo el documento al que se iba
  page.on('framenavigated', (frame) => {
    if (frame === page.mainFrame() && frame.url() === destino) enCamino = false
  })
  // una navegacion que termina sin documento nuevo (redireccion, 204) o que
  // falla tambien cierra el tramo
  const cerrarTramo = (request) => {
    if (request.isNavigationRequest() && request.frame() === page.mainFrame()) enCamino = false
  }
  page.on('requestfinished', cerrarTramo)
  page.on('requestfailed', (request) => {
    cerrarTramo(request)
    // favicon y compania no importan; lo que importa es que la app pida algo
    // suyo y no este
    const url = request.url()
    if (!url.includes('/api/') && !url.includes('/assets/')) return
    const motivo = request.failure()?.errorText
    const origen = nacio.get(request)
    const delDocumentoViejo = origen && (origen.enCamino || origen.navegacion < navegacion)
    if (motivo === 'net::ERR_ABORTED' && delDocumentoViejo) return
    errores.push(`request fallida: ${url} (${motivo})`)
  })
  return errores
}
