import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 180: seed_demo no trae `game_version`, asi que las temporadas entran
// interceptando la API y ningun numero del seed se mueve.

test.afterEach(async ({ page }) => {
  await page.unrouteAll({ behavior: 'ignoreErrors' })
})

const panelDe = (page) =>
  page.locator('section.panel', { has: page.getByRole('heading', { name: 'Por temporada', exact: true }) })

test('Tendencias dice que las partidas de la demo no traen temporada', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { by_season: filas } = await (await page.request.get('/api/trends/')).json()
  expect(filas).toHaveLength(1)
  expect(filas[0]).toMatchObject({ season: '', matches: 29, rounds: 203 })

  await page.goto('/tendencias')
  const celdas = panelDe(page).locator('tbody tr').locator('td')
  await expect(celdas.nth(0)).toHaveText('Sin temporada')
  await expect(celdas.nth(1)).toHaveText('29')
  await expect(celdas.nth(3)).toHaveText('203')
  await expect(panelDe(page)).toContainText('Estas partidas no dicen de qué temporada son.')
  await expect(panelDe(page)).toContainText('según la versión que grabó el replay')
  expect(errores).toEqual([])
})

test('Tendencias ordena las temporadas de la más nueva a la más vieja', async ({ page }) => {
  const errores = vigilarConsola(page)
  const fila = (season, rounds, kd) => ({
    season, matches: 5, matches_decided: 4, matches_won: 3, match_winrate: 75, rounds, rounds_won: 20,
    winrate: 57.1, kd, rating: 1.05,
  })
  await page.route('**/api/trends/**', async (ruta) => {
    const respuesta = await ruta.fetch()
    const by_season = [fila('Y11S1', 35, 1.2), fila('Y10S4', 7, 0.9), fila('Y9S4', 40, 1.5)]
    await ruta.fulfill({ response: respuesta, json: { ...(await respuesta.json()), by_season } })
  })
  await page.goto('/tendencias')
  const panel = panelDe(page)
  const temporadas = panel.locator('tbody tr td:first-child')
  await expect(temporadas).toHaveText(['Y11S1', 'Y10S4', 'Y9S4'])
  await expect(panel.locator('tbody tr').first().locator('td')).toHaveText(
    ['Y11S1', '5', '75%', '35', '57%', '1.20', '1.05'],
  )
  await expect(panel).toContainText('Ojo: alguna fila tiene menos de 30 rondas')
  await expect(panel.locator('.note')).toHaveCount(0)

  await panel.getByRole('button', { name: 'K/D' }).click()
  await expect(temporadas).toHaveText(['Y9S4', 'Y11S1', 'Y10S4'])
  expect(errores).toEqual([])
})
