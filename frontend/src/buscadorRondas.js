/**
 * Buscador de rondas (`/rondas`, ficha 159): tipos, textos y filas, sin React.
 * Los numeros salen de `/api/rounds/`.
 */

import { queryDeFiltros } from './filtrosUrl.js'
import { MUESTRA_CORTE } from './muestra.js'

/** Rondas por pagina: el detalle la necesita para volver a la que tiene su ronda. */
export const POR_PAGINA = 50

/** Las claves son las de `TIPOS_DE_RONDA` del backend y van en la URL. */
export const TIPOS = [
  { value: 'clutch-ganado', label: 'Ganaste un 1vX' },
  { value: 'clutch-perdido', label: 'Perdiste un 1vX' },
  { value: 'apertura-ganada', label: 'Ganaste la apertura' },
  { value: 'apertura-perdida', label: 'Perdiste la apertura' },
  { value: 'apertura-sin-trade', label: 'Perdiste la apertura sin trade' },
  { value: 'muerte-sin-trade', label: 'Moriste sin trade' },
  { value: 'tres-bajas', label: '3 bajas o más' },
  { value: 'perdida-vivo', label: 'Perdiste vivo' },
]

export const RESULTADOS = [
  { value: '', label: 'Todas' },
  { value: 'ganada', label: 'Ganadas' },
  { value: 'perdida', label: 'Perdidas' },
]

/** Tipos cuyo resultado ya fija la definicion: su winrate siempre es 100 (el primero) o 0. */
const RESULTADO_FIJO = ['clutch-ganado', 'clutch-perdido', 'perdida-vivo']

/** El tipo del segmento de la ruta; uno inventado se lee como "todas" (`''`). */
export function tipoDeRuta(param) {
  return TIPOS.some((tipo) => tipo.value === param) ? param : ''
}

export function rutaDeTipo(tipo) {
  return tipo ? `/rondas/${tipo}` : '/rondas'
}

/** Un winrate que la busqueda ya fijo (0% o 100%) no dice nada. */
export function muestraWinrate(tipo, resultado) {
  return !resultado && !RESULTADO_FIJO.includes(tipo)
}

/** "27 rondas · ganaste el 48% (12 de 25), pocas rondas · 2 sin ganador." */
export function resumen(data, tipo, resultado) {
  const total = data?.total || 0
  const conGanador = data?.decided || 0
  const partes = [`${total} ronda${total === 1 ? '' : 's'}`]
  if (conGanador && muestraWinrate(tipo, resultado)) {
    const aviso = conGanador < MUESTRA_CORTE ? ', pocas rondas' : ''
    partes.push(`ganaste el ${data.winrate.toFixed(0)}% (${data.won} de ${conGanador})${aviso}`)
  }
  if (total > conGanador) partes.push(`${total - conGanador} sin ganador`)
  return `${partes.join(' · ')}.`
}

/**
 * Para `offsetVigente`: con otra busqueda se vuelve a la primera pagina. No es
 * la clave de Partidas, que ignora lado, operador y sitio. Con la query
 * canonica y no con `qs`, que depende del orden en que se eligieron.
 */
export function claveDeBusqueda(filtros, tipo, resultado) {
  return `${queryDeFiltros(filtros)}|${tipo}|${resultado}`
}

/** `number` es el de la base (0 = R1); `orden` fija el de la API en la tabla. */
export function filasDeRondas(rounds) {
  return (rounds || []).map((ronda, orden) => ({
    ...ronda,
    orden,
    clave: `${ronda.match_id}-${ronda.number}`,
    ronda: ronda.number + 1,
    fecha: ronda.played_at.slice(0, 16).replace('T', ' '),
    muerte: ronda.died ? 'Sí' : 'No',
    resultado: ronda.won === null ? 'Sin ganador' : ronda.won ? 'Ganada' : 'Perdida',
  }))
}
