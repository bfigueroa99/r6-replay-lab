import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 151 (WCAG 2.5.8, objetivo minimo 24x24 CSS px): ningun enlace ni
// boton visible mide menos de 24 px de alto; los botones de orden de columna,
// tampoco de ancho. Se exceptua el enlace en linea dentro de un parrafo, como
// dice la norma.

// Lo que queda por debajo de 24 px con su motivo (la lista del criterio 3):
// `{ selector, texto, motivo }`, comparados exactos.
const EXCEPCIONES = []

const ANCHOS = [
  { ancho: 1280, alto: 900 },
  { ancho: 390, alto: 844 },
]

async function chicos(page) {
  return page.locator('a:visible, button:visible').evaluateAll((els) =>
    els
      .filter((el) => !el.closest('p'))
      .map((el) => {
        const caja = el.getBoundingClientRect()
        const clase = el.className && typeof el.className === 'string' ? `.${el.className.trim().split(/\s+/).join('.')}` : ''
        const padre = el.parentElement ? el.parentElement.tagName.toLowerCase() : ''
        return {
          selector: `${padre} ${el.tagName.toLowerCase()}${clase}`,
          texto: el.textContent.trim().slice(0, 30),
          alto: caja.height,
          // el ancho solo en los botones de orden: un enlace de texto corto es ancho por su texto
          angosto: el.classList.contains('th-orden') && caja.width < 24,
        }
      })
      .filter((e) => e.alto > 0 && (e.alto < 24 || e.angosto)),
  )
}

for (const { ancho, alto } of ANCHOS) {
  test.describe(`a ${ancho} px`, () => {
    test.use({ viewport: { width: ancho, height: alto } })

    for (const ruta of ['/', '/partidas', 'detalle']) {
      test(`en ${ruta} ningun objetivo mide menos de 24 px de alto`, async ({ page, request }) => {
        const errores = vigilarConsola(page)
        let destino = ruta
        if (ruta === 'detalle') {
          const { matches } = await (await request.get('/api/matches/?limit=1')).json()
          destino = `/partidas/${matches[0].id}`
        }
        await page.goto(destino)
        await expect(page.locator('h1')).toBeVisible()
        await expect(page.locator('.loading')).toHaveCount(0)

        const quedan = (await chicos(page)).filter(
          (e) => !EXCEPCIONES.some((x) => e.selector === x.selector && e.texto === x.texto),
        )
        expect(quedan).toEqual([])

        expect(errores).toEqual([])
      })
    }
  })
}
