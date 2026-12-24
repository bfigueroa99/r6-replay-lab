import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

const LADO = { Attack: 'Ataque', Defense: 'Defensa' }

test('Tendencias muestra qué hace tu equipo con la primera baja', async ({ page }) => {
  const errores = vigilarConsola(page)
  const pedir = async (query = '') => (await page.request.get(`/api/rounds/first-kill/${query}`)).json()
  const { min_rounds: minimo, sides, maps, apart } = await pedir()
  // el seed tiene los dos lados, grupos a cada lado del minimo y ninguna ronda aparte
  expect(sides.map((f) => [f.side, f.rounds, f.team_rounds, f.rival_rounds])).toEqual([
    ['Attack', 116, 18, 98],
    ['Defense', 87, 12, 75],
  ])
  expect(apart).toEqual({ no_winner: 0, no_kills: 0, other: 0 })
  expect(maps.some((f) => f.team_low)).toBe(true)
  expect(maps.some((f) => !f.rival_low)).toBe(true)
  // los mapas de un lado suman lo que dice su total
  for (const lado of sides) {
    const suyos = maps.filter((f) => f.side === lado.side)
    for (const clave of ['rounds', 'team_rounds', 'team_won', 'rival_rounds', 'rival_won']) {
      expect(suyos.reduce((suma, f) => suma + f[clave], 0)).toBe(lado[clave])
    }
  }

  await page.goto('/tendencias')
  const panel = page
    .locator('section.panel')
    .filter({ has: page.getByRole('heading', { name: 'Qué hace tu equipo con la primera baja', exact: true }) })
  const tablas = panel.locator('table')
  await expect(tablas).toHaveCount(2)

  const winrate = (f, grupo) => {
    const rondas = f[`${grupo}_rounds`]
    if (!rondas) return '—'
    return `${f[`${grupo}_winrate`].toFixed(0)}%${rondas < minimo ? '*' : ''}`
  }
  const celdas = (f) => [
    LADO[f.side],
    String(f.rounds),
    String(f.team_rounds),
    winrate(f, 'team'),
    String(f.rival_rounds),
    winrate(f, 'rival'),
  ]
  const porLado = tablas.nth(0).locator('tbody tr')
  await expect(porLado).toHaveCount(sides.length)
  for (const [i, f] of sides.entries()) await expect(porLado.nth(i).locator('td')).toHaveText(celdas(f))
  const porMapa = tablas.nth(1).locator('tbody tr')
  await expect(porMapa).toHaveCount(maps.length)
  for (const [i, f] of maps.entries()) {
    await expect(porMapa.nth(i).locator('td')).toHaveText([f.map, ...celdas(f)])
  }
  await expect(panel).toContainText(`* menos de ${minimo} rondas: el winrate puede ser varianza.`)
  await expect(panel).not.toContainText('Fuera de la tabla')

  // los filtros de la pagina mandan tambien aca
  await page.goto('/tendencias?side=Defense')
  await expect(porLado).toHaveCount(1)
  await expect(porLado).toContainText('Defensa')
  await expect(porMapa.filter({ hasText: 'Ataque' })).toHaveCount(0)

  expect(errores).toEqual([])
})

test('Tendencias dice qué rondas quedaron fuera de la primera baja', async ({ page }) => {
  const errores = vigilarConsola(page)
  // el seed no tiene ninguna: la respuesta se arma a mano
  await page.route('**/api/rounds/first-kill/**', (route) =>
    route.fulfill({ json: { min_rounds: 15, sides: [], maps: [], apart: { no_winner: 1, no_kills: 3, other: 2 } } }),
  )
  await page.goto('/tendencias')
  const panel = page
    .locator('section.panel')
    .filter({ has: page.getByRole('heading', { name: 'Qué hace tu equipo con la primera baja', exact: true }) })
  await expect(panel).toContainText('Ninguna ronda con una primera baja entre rivales con estos filtros.')
  await expect(panel).toContainText(
    'Fuera de la tabla: 3 rondas sin bajas, 2 que abrió un teamkill o una muerte sin autor conocido y 1 sin ganador.',
  )
  await expect(panel.locator('table')).toHaveCount(0)
  expect(errores).toEqual([])
})
