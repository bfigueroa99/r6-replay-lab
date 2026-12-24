import fs from 'node:fs'

import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

const TITULO = 'Rivales que te ganan el 1vX'
const panelDe = (page) =>
  page.locator('section.panel').filter({ has: page.getByRole('heading', { name: TITULO, exact: true }) })

const caso = (attempts, escaped, pct) => ({ attempts, escaped, pct, low_sample: attempts < 5 })

test('Duelos dice que ningún rival quedó solo con los datos de la demo', async ({ page }) => {
  const errores = vigilarConsola(page)
  // en seed_demo ningun rival tiene `clutch_vs`
  const datos = await (await page.request.get('/api/duels/rival-clutches/')).json()
  expect(datos.total.attempts).toBe(0)

  await page.goto('/duelos')
  const panel = panelDe(page)
  await expect(panel).toContainText('Ningún rival quedó solo contra tu equipo con estos filtros.')
  await expect(panel.locator('table')).toHaveCount(0)
  expect(errores).toEqual([])
})

test('Duelos muestra cuántos 1vX te ganan, por situación y por rival', async ({ page }) => {
  const errores = vigilarConsola(page)
  // un jugador que existe: el enlace tiene que abrir su perfil sin ensuciar la consola
  const { nemesis } = await (await page.request.get('/api/duels/?min_duels=1')).json()
  const { player_id: id, username } = nemesis[0]
  const pedidos = []
  await page.route('**/api/duels/rival-clutches/**', (route) => {
    pedidos.push(new URL(route.request().url()).searchParams.get('side'))
    return route.fulfill({
      json: {
        min_attempts: 5,
        total: caso(15, 7, 46.7),
        by_vs: [
          { vs: 1, label: '1v1', ...caso(10, 6, 60) },
          { vs: 2, label: '1v2', ...caso(3, 1, 33.3) },
          { vs: 3, label: '1v3+', ...caso(2, 0, 0) },
        ],
        rivals: [{ player_id: id, username, ...caso(3, 2, 66.7) }],
        single_attempt: 12,
      },
    })
  })

  await page.goto('/duelos?side=Attack')
  const panel = panelDe(page)
  const [tramos, rivales] = [panel.locator('table').nth(0), panel.locator('table').nth(1)]
  await expect(tramos.locator('tbody tr')).toHaveCount(4)
  await expect(tramos.locator('tbody tr').nth(0).locator('td')).toHaveText(['1v1', '10', '6', '60%'])
  await expect(tramos.locator('tbody tr').nth(1).locator('td')).toHaveText(['1v2', '3', '1', '33%*'])
  await expect(tramos.locator('tbody tr').nth(2).locator('td')).toHaveText(['1v3+', '2', '0', '0%*'])
  await expect(tramos.locator('tbody tr').nth(3).locator('td')).toHaveText(['Total', '15', '7', '47%'])
  await expect(rivales.locator('tbody tr').locator('td')).toHaveText([username, '3', '2', '67%*'])
  await expect(panel).toContainText('Otros 12 rivales tuvieron un solo intento.')
  await expect(panel).toContainText('* menos de 5 intentos: puede ser varianza.')
  // los filtros de la barra llegan a la consulta del panel
  expect(new Set(pedidos)).toEqual(new Set(['Attack']))

  const [descarga] = await Promise.all([
    page.waitForEvent('download'),
    panel.getByRole('button', { name: 'Descargar CSV' }).first().click(),
  ])
  expect(descarga.suggestedFilename()).toMatch(/^clutch-rival-\d/)
  const lineas = fs.readFileSync(await descarga.path(), 'utf-8').split('\r\n')
  expect(lineas.slice(1)).toEqual(['1v1;10;6;60', '1v2;3;1;33,3', '1v3+;2;0;0', 'Total;15;7;46,7'])

  await rivales.getByRole('link', { name: username, exact: true }).click()
  await expect(page).toHaveURL(new RegExp(`/jugadores/${id}(\\?|$)`))
  await expect(page.getByRole('heading', { level: 1 })).toContainText(username)
  expect(errores).toEqual([])
})
