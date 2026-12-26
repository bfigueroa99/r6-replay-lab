import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 174: la tabla de jugadores ensanchaba la columna del detalle de la ronda y el
// panel, con `overflow: hidden`, cortaba el resumen y el feed sin forma de verlos.

async function abrirRonda(page, request) {
  const { matches } = await (await request.get('/api/matches/?limit=1')).json()
  await page.goto(`/partidas/${matches[0].id}#ronda-1`)
  await expect(page.locator('.round-detail')).toBeVisible()
}

for (const width of [375, 430]) {
  test(`a ${width} px el detalle de la ronda entra y solo la tabla se desplaza`, async ({ page, request }) => {
    const errores = vigilarConsola(page)
    await page.setViewportSize({ width, height: 844 })
    await abrirRonda(page, request)

    const afuera = await page.locator('#rondas').evaluate((panel) => {
      const borde = panel.getBoundingClientRect().right - parseFloat(getComputedStyle(panel).paddingRight)
      return ['.resumen', '.round-detail .note', '.timeline'].map((selector) => {
        const caja = panel.querySelector(selector)?.getBoundingClientRect()
        return [selector, caja ? Math.max(0, Math.round(caja.right - borde)) : 'no esta']
      })
    })
    expect(afuera).toEqual([['.resumen', 0], ['.round-detail .note', 0], ['.timeline', 0]])

    const tabla = page.locator('.round-detail').getByRole('region', { name: /Jugadores de la ronda/ })
    await tabla.focus()
    for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowRight')
    await expect.poll(() => tabla.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0)
    // la flecha tambien pasa de ronda: dentro de la tabla solo la desplaza
    await expect(page.locator('#rondas .round-tab.active .n')).toHaveText('R1')

    expect(errores).toEqual([])
  })
}

test('a 1280 px el detalle de la ronda sigue en dos columnas', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  await page.setViewportSize({ width: 1280, height: 844 })
  await abrirRonda(page, request)
  const [feed, jugadores] = await page
    .locator('.round-detail > div')
    .evaluateAll((columnas) => columnas.map((c) => ({ top: c.getBoundingClientRect().top, left: c.getBoundingClientRect().left })))
  expect(jugadores.top).toBe(feed.top)
  expect(jugadores.left).toBeGreaterThan(feed.left)
  expect(errores).toEqual([])
})
