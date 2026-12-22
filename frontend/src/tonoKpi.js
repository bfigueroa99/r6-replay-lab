/**
 * Color de las tarjetas KPI y su referencia (ficha 154). El color solo no
 * alcanza (WCAG 1.4.1): cada tarjeta con tono lleva tambien una marca y el
 * umbral que la decide. Los umbrales son los de siempre, sacados de la linea.
 */

/** Tarjetas del Inicio, con el valor ya normalizado a 0-100. */
export const UMBRAL_INICIO = { alto: 55, bajo: 42 }

/** Tarjeta "Ganados" de Duelos. */
export const UMBRAL_DUELOS = { alto: 50, bajo: 40 }

/** `{ tono, marca }` del valor: verde y ▲ desde `alto`, rojo y ▼ hasta `bajo`. */
export function tonoKpi(valor, { alto, bajo }) {
  if (valor === null || valor === undefined) return { tono: '', marca: '' }
  if (valor >= alto) return { tono: 'good', marca: '▲' }
  if (valor <= bajo) return { tono: 'bad', marca: '▼' }
  return { tono: '', marca: '' }
}

const FORMATOS = {
  // como `pct` de ui.jsx: sin espacio, asi la referencia se lee igual que la cifra
  pct: (n) => `${n}%`,
  ratio: (n) => n.toFixed(2),
}

/**
 * La referencia en la unidad de la tarjeta. `alto` y `bajo` ya vienen en esa
 * unidad; con `menosEsMejor` (muertes sin trade) el verde es el valor bajo.
 */
export function textoReferencia({ alto, bajo, menosEsMejor = false }, formato) {
  const f = FORMATOS[formato]
  return menosEsMejor
    ? `verde hasta ${f(alto)}, rojo desde ${f(bajo)}`
    : `verde desde ${f(alto)}, rojo hasta ${f(bajo)}`
}

/**
 * Referencias de las tarjetas del Inicio, en su unidad: los factores que
 * normalizan `value_` en Dashboard.jsx (K/D * 50, KPR * 60, 100 - sin trade)
 * llevados al umbral.
 */
export const REFERENCIAS_INICIO = {
  pct: textoReferencia(UMBRAL_INICIO, 'pct'),
  kd: textoReferencia({ alto: UMBRAL_INICIO.alto / 50, bajo: UMBRAL_INICIO.bajo / 50 }, 'ratio'),
  kpr: textoReferencia({ alto: UMBRAL_INICIO.alto / 60, bajo: UMBRAL_INICIO.bajo / 60 }, 'ratio'),
  sinTrade: textoReferencia(
    { alto: 100 - UMBRAL_INICIO.alto, bajo: 100 - UMBRAL_INICIO.bajo, menosEsMejor: true },
    'pct',
  ),
}

/** Referencia de "Ganados" en Duelos. */
export const REFERENCIA_DUELOS = textoReferencia(UMBRAL_DUELOS, 'pct')
