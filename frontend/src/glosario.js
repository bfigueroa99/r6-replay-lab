/**
 * Glosario de metricas (ficha 156, WCAG 3.1.3): los terminos de juego que la
 * app usa sin explicar, cada uno en una linea. El texto sale de su fila de
 * `docs/metricas.md` (`fila`), acortado y sin inventar nada: el detalle y los
 * casos borde siguen alla. Un test compara `fila` con ese archivo, asi un
 * cambio de nombre alla no deja una entrada colgada aca.
 */

export const GLOSARIO = [
  {
    id: 'kst',
    termino: 'KST',
    definicion:
      '% de rondas en que mataste, sobreviviste o te vengaron. Es el KOST sin la O de objetivo, que el replay no trae.',
    fila: 'KST',
  },
  {
    id: 'apertura',
    termino: 'Duelo de apertura',
    definicion:
      'La primera baja de la ronda, si estuviste en ese primer contacto: la ganas si la hiciste tú y la pierdes si caíste tú.',
    fila: 'Duelos de apertura',
  },
  {
    id: 'entry',
    termino: 'Entry kill',
    definicion:
      'La primera baja de tu equipo en la ronda. No es lo mismo que la apertura: si el rival abrió, tu entry sigue en juego.',
    fila: 'Entry kill',
  },
  {
    id: 'trade',
    termino: 'Muerte tradeada',
    definicion: 'Moriste y un compañero mató a quien te mató dentro de la ventana de trade: tu muerte costó poco.',
    fila: 'Muerte tradeada',
  },
  {
    id: 'sin-trade',
    termino: 'Muerte sin trade',
    definicion: 'Moriste y nadie te vengó: tu equipo queda 4 contra 5 gratis. Es la muerte que realmente pierde rondas.',
    fila: 'Muerte sin trade',
  },
  {
    id: 'ganada-devuelta',
    termino: 'Apertura ganada devuelta',
    definicion: 'Ganaste la apertura, pero el equipo de tu víctima te mató dentro de la ventana de trade.',
    fila: 'Aperturas limpias, devueltas y vengadas',
  },
  {
    id: 'perdida-vengada',
    termino: 'Apertura perdida vengada',
    definicion: 'Perdiste la apertura y un compañero vengó tu muerte dentro de la ventana de trade.',
    fila: 'Aperturas limpias, devueltas y vengadas',
  },
  {
    id: 'clutch',
    termino: '1vX (clutch)',
    definicion:
      'Ronda en la que quedaste último de tu equipo y la ganaste. La X son tus bajas desde que quedaste solo más los rivales vivos al final.',
    fila: '1vX (clutch)',
  },
]

/** La entrada de un id (el ancla de la URL), o null. */
export function entradaDe(id) {
  return GLOSARIO.find((e) => e.id === id) ?? null
}
