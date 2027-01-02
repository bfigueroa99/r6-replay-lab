/**
 * Los vivos de cada equipo a lo largo de una ronda (ficha 177). Repite el
 * recorrido de `ventaja_maxima` (metrics.py), que decide el +N de la pestaña:
 * los dos leen los casos de casosLineaDeVivos.json para no contradecirse.
 */

const SALIDAS = ['Kill', 'Death', 'PlayerLeave']

/** Pasos `{ mios, suyos, segundo }`: el arranque y uno por cada momento con salidas, o nada si nadie salio. */
export function lineaDeVivos(ronda, miEquipo) {
  const vivos = new Map((ronda?.players ?? []).map((p) => [p.username, p.team_index]))
  const contar = () => {
    const mios = [...vivos.values()].filter((equipo) => equipo === miEquipo).length
    return { mios, suyos: vivos.size - mios }
  }
  const arranque = contar()
  if (!arranque.mios || !arranque.suyos) return []

  // por `order` y no por reloj: el feed manda aunque algun reloj venga cruzado
  const eventos = [...(ronda.events ?? [])].sort((a, b) => a.order - b.order)
  // tras el plant el juego deja de emitir el reloj y todo hereda el ultimo: ahi
  // el mismo valor ya no dice que dos salidas fueran simultaneas
  const relojFinal = eventos.findLast((e) => e.clock && SALIDAS.includes(e.kind))?.clock

  const pasos = [{ ...arranque, segundo: null }]
  let relojDelPaso = null
  let finalVisto = false
  eventos.forEach((e, i) => {
    if (!SALIDAS.includes(e.kind)) return
    const nick = e.kind === 'Kill' ? e.target : e.actor
    if (!vivos.delete(nick)) return

    const esFinal = !!e.clock && e.clock === relojFinal
    const reloj = e.clock && !esFinal ? e.clock : null
    if (reloj !== null && reloj === relojDelPaso) {
      Object.assign(pasos.at(-1), contar())
      return
    }
    pasos.push({ ...contar(), segundo: segundoDe(e, eventos.slice(i + 1), esFinal && finalVisto) })
    relojDelPaso = reloj
    finalVisto ||= esFinal
  })
  return pasos.length > 1 ? pasos : []
}

function segundoDe(evento, siguientes, relojParado) {
  if (!evento.clock || relojParado || !Number.isFinite(evento.elapsed)) return null
  // el reloj solo sube al pasar de la preparacion a la accion: quien se fue antes
  // no llego a jugarla, y su `elapsed` da un segundo falso (como `_salidas`, narrative.py)
  if (evento.kind === 'PlayerLeave' && siguientes.some((e) => e.clock > evento.clock)) return 0
  return Math.round(evento.elapsed)
}

export function estadoDe({ mios, suyos }) {
  if (mios === suyos) return 'parejo'
  return mios > suyos ? 'ventaja' : 'desventaja'
}
