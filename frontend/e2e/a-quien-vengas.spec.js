import fs from 'node:fs'

import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

const panelDe = (page) =>
  page.locator('section.panel').filter({ has: page.getByRole('heading', { name: 'A cuántos vengas', exact: true }) })

test('Compañeros dice que no hubo a quién vengar con los datos de la demo', async ({ page }) => {
  const errores = vigilarConsola(page)
  // el feed de seed_demo no tiene ninguna baja de un companero
  const { avenge_chances: datos } = await (await page.request.get('/api/teammates/')).json()
  expect(datos).toEqual({ min_chances: 30, rows: [] })

  await page.goto('/companeros')
  const panel = panelDe(page)
  await expect(panel).toContainText('Ningún compañero cayó ante un rival contigo vivo con estos filtros.')
  await expect(panel.locator('table')).toHaveCount(0)
  await expect(panel).not.toContainText('puede ser varianza')
  expect(errores).toEqual([])
})

test('Compañeros muestra a cuántos vengas por lado', async ({ page }) => {
  const errores = vigilarConsola(page)
  const real = await (await page.request.get('/api/teammates/')).json()
  const rows = [
    { side: 'Attack', chances: 40, by_me: 9, by_other: 6, nobody: 25, by_me_pct: 22.5, nobody_pct: 62.5, low: false },
    { side: 'Defense', chances: 12, by_me: 3, by_other: 0, nobody: 9, by_me_pct: 25, nobody_pct: 75, low: true },
    { side: 'total', chances: 52, by_me: 12, by_other: 6, nobody: 34, by_me_pct: 23.1, nobody_pct: 65.4, low: false },
  ]
  await page.route('**/api/teammates/**', (route) =>
    route.fulfill({ json: { ...real, avenge_chances: { min_chances: 30, rows } } }),
  )

  await page.goto('/companeros')
  const panel = panelDe(page)
  await expect(panel).toContainText('El replay no trae posiciones')
  const filas = panel.locator('tbody tr')
  await expect(filas).toHaveCount(3)
  await expect(filas.nth(0).locator('td')).toHaveText(['Ataque', '40', '9', '23%', '6', '25', '63%'])
  await expect(filas.nth(1).locator('td')).toHaveText(['Defensa', '12', '3', '25%*', '0', '9', '75%*'])
  await expect(filas.nth(2).locator('td')).toHaveText(['Total', '52', '12', '23%', '6', '34', '65%'])
  await expect(panel).toContainText('* menos de 30 oportunidades: puede ser varianza.')

  // «Lado» se pinta con un chip: sin su `csv` el archivo diria Attack y total
  const [descarga] = await Promise.all([
    page.waitForEvent('download'),
    panel.getByRole('button', { name: 'Descargar CSV' }).click(),
  ])
  expect(descarga.suggestedFilename()).toMatch(/^a-cuantos-vengas-/)
  const lineas = fs.readFileSync(await descarga.path(), 'utf-8').split('\r\n').slice(1)
  expect(lineas).toEqual(['Ataque;40;9;22,5;6;25;62,5', 'Defensa;12;3;25;0;9;75', 'Total;52;12;23,1;6;34;65,4'])
  expect(errores).toEqual([])
})
