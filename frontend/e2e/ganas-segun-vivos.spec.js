import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

const TITULO = 'Cuánto ganas según los vivos'
const panelDe = (page) =>
  page.locator('section.panel').filter({ has: page.getByRole('heading', { name: TITULO, exact: true }) })

test('Duelos dice cuántas rondas ganas según los vivos, igual que la API', async ({ page }) => {
  const errores = vigilarConsola(page)
  const datos = await (await page.request.get('/api/duels/by-alive/')).json()
  expect(datos.states.length).toBeGreaterThan(5)

  await page.goto('/duelos')
  const panel = panelDe(page)
  await expect(panel.getByRole('heading', { level: 3 })).toHaveText(['Total', 'Ataque', 'Defensa'])
  const total = panel.locator('table').first()
  const columnas = await total.getByRole('columnheader').allTextContents()
  expect(columnas[0]).toBe('Tus vivos')
  for (const { allies, enemies, rounds, winrate } of datos.states) {
    const fila = total.getByRole('row').filter({ has: page.getByRole('rowheader', { name: String(allies), exact: true }) })
    // el encabezado de fila no es `cell`: la columna 0 es la esquina
    const celda = fila.getByRole('cell').nth(columnas.indexOf(`vs ${enemies}`) - 1)
    await expect(celda).toContainText(new RegExp(`^${Math.round(winrate)}%${rounds < 30 ? '\\*' : ''}${rounds} rondas?$`))
  }
  await expect(panel).toContainText('las celdas no se suman')
  expect(errores).toEqual([])
})

test('a 320 px la matriz de vivos se desplaza en su caja y no la página', async ({ page }) => {
  const errores = vigilarConsola(page)
  const states = [5, 4, 3, 2, 1].flatMap((allies) =>
    [5, 4, 3, 2, 1].map((enemies) => ({ allies, enemies, rounds: 1200, won: 600, winrate: 50 })),
  )
  await page.route('**/api/duels/by-alive/**', (ruta) =>
    ruta.fulfill({ json: { rounds: 1200, states, sides: [{ side: 'Attack', rounds: 1200, states: states.slice(0, 1) }] } }),
  )
  await page.setViewportSize({ width: 320, height: 700 })
  await page.goto('/duelos')
  const region = panelDe(page).getByRole('region', { name: `Tabla: ${TITULO}, Total` })
  await expect(region).toHaveAttribute('tabindex', '0')
  await region.focus()
  await page.keyboard.press('ArrowRight')
  await expect.poll(() => region.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0)
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0)

  // un estado por el que ese lado no paso
  const ataque = panelDe(page).locator('table').nth(1)
  await expect(ataque.getByRole('cell').first()).toHaveText('50%1200 rondas')
  await expect(ataque.getByRole('cell').nth(1)).toHaveText('—sin rondas')
  await expect(panelDe(page)).not.toContainText('puede ser varianza')
  expect(errores).toEqual([])
})

test('sin rondas con ganador lo dice', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.route('**/api/duels/by-alive/**', (ruta) => ruta.fulfill({ json: { rounds: 0, states: [], sides: [] } }))
  await page.goto('/duelos')
  await expect(panelDe(page)).toContainText('No hay rondas con ganador con estos filtros.')
  await expect(panelDe(page).locator('table')).toHaveCount(0)
  expect(errores).toEqual([])
})
