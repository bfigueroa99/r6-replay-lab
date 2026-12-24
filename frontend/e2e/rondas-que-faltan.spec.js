import fs from 'node:fs'

import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

const RUTA = '**/api/import/missing-rounds/'
const panelDe = (page) => page.locator('#rondas-que-faltan')

test('Datos lista las partidas a las que puede faltarles el final', async ({ page }) => {
  const errores = vigilarConsola(page)
  // seed_demo son todas Ranked 4-3, un marcador que la regla no cierra
  const { matches } = await (await page.request.get('/api/import/missing-rounds/')).json()
  expect(matches).toHaveLength(29)

  await page.goto('/datos')
  const panel = panelDe(page)
  await expect(panel).toContainText('29 partidas. No entran en Remontadas y derrumbes')
  const filas = panel.locator('tbody tr')
  await expect(filas).toHaveCount(29)
  await expect(filas.first()).toContainText('Puede faltar el final, o alguien abandonó')
  await expect(filas.first()).toContainText(matches[0].folder)

  await filas.first().getByRole('link').click()
  await expect(page).toHaveURL(new RegExp(`/partidas/${matches[0].id}$`))
  await expect(page.locator('h1')).toBeVisible()
  await page.waitForLoadState('networkidle')

  expect(errores).toEqual([])
})

test('dice qué rondas faltan y marca la excluida', async ({ page }) => {
  const errores = vigilarConsola(page)
  const fila = {
    map: 'Bank', score: '4-2', won: true, result: 'Victoria', excluded: false,
    rounds: 5, missing_start: 0, missing_middle: [], maybe_end: false,
  }
  await page.route(RUTA, (route) =>
    route.fulfill({
      json: {
        matches: [
          { ...fila, id: 3, played_at: '2026-09-03T20:00:00', folder: 'Match-3', missing_middle: ['R3', 'R5'] },
          { ...fila, id: 2, played_at: '2026-09-02T20:00:00', folder: 'Match-2', missing_start: 2 },
          { ...fila, id: 1, played_at: '2026-09-01T20:00:00', folder: 'Match-1', rounds: 0, excluded: true },
        ],
      },
    }),
  )
  await page.goto('/datos')

  const filas = panelDe(page).locator('tbody tr')
  await expect(filas).toHaveCount(3)
  await expect(filas.nth(0)).toContainText('Faltan R3 y R5')
  await expect(filas.nth(1)).toContainText('Faltan las 2 primeras')
  await expect(filas.nth(2)).toContainText('No quedó ninguna ronda')
  await expect(panelDe(page).locator('.chip', { hasText: 'excluida' })).toHaveCount(1)
  await expect(filas.nth(2)).toContainText('excluida')
  await expect(panelDe(page)).toContainText('dale a «Importar replays»: la partida se completa sola')
  await expect(panelDe(page)).not.toContainText('manage.py')

  // «Qué falta» se arma en el navegador: sin su `csv` la columna saldria vacia
  const [descarga] = await Promise.all([
    page.waitForEvent('download'),
    panelDe(page).getByRole('button', { name: 'Descargar CSV' }).click(),
  ])
  expect(descarga.suggestedFilename()).toMatch(/^rondas-que-faltan-/)
  const [cabecera, ...lineas] = fs.readFileSync(await descarga.path(), 'utf-8').split('\r\n')
  const columna = cabecera.split(';').indexOf('Qué falta')
  expect(lineas.map((linea) => linea.split(';')[columna])).toEqual([
    'Faltan R3 y R5',
    'Faltan las 2 primeras',
    'No quedó ninguna ronda',
  ])

  expect(errores).toEqual([])
})

test('sin ninguna lo dice, pero no mientras carga', async ({ page }) => {
  const errores = vigilarConsola(page)
  let soltar
  const espera = new Promise((listo) => {
    soltar = listo
  })
  await page.route(RUTA, async (route) => {
    await espera
    await route.fulfill({ json: { matches: [] } })
  })
  await page.goto('/datos')

  await expect(panelDe(page)).toContainText('Cargando…')
  await expect(panelDe(page)).not.toContainText('No falta ninguna ronda')
  soltar()
  await expect(panelDe(page)).toContainText('No falta ninguna ronda en tus partidas.')
  await expect(panelDe(page).locator('table')).toHaveCount(0)

  expect(errores).toEqual([])
})

// sin vigilarConsola: Chromium anota el 500 que la prueba provoca
test('si falla, el resto de Datos sigue', async ({ page }) => {
  await page.route(RUTA, (route) => route.fulfill({ status: 500, json: { error: 'roto' } }))
  await page.goto('/datos')

  await expect(panelDe(page)).toContainText('No se pudo leer qué rondas faltan')
  await expect(page.getByRole('heading', { name: 'Tus rondas en CSV', exact: true })).toBeVisible()
})
