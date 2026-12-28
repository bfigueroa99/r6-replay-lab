import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 177: la tira de vivos del detalle de la ronda.

const tiraDe = (page) => page.getByRole('list', { name: 'Vivos, tu equipo primero' })

/** Los pasos de la tira como `[mios, suyos]`. */
const pasosDe = async (page) =>
  (await tiraDe(page).locator('li b').allTextContents()).map((t) => t.split('v').map(Number))

/** La primera partida del seed con una ronda que cumple `sirve`, y esa ronda. */
async function buscarRonda(request, sirve) {
  const { matches } = await (await request.get('/api/matches/?limit=50')).json()
  for (const { id } of matches) {
    const datos = await (await request.get(`/api/matches/${id}/`)).json()
    const ronda = datos.rounds.find(sirve)
    if (ronda) return { id, ronda, datos }
  }
  throw new Error('seed_demo no trae una ronda asi')
}

test('la tira arranca con los jugadores de la ronda y llega al mismo +N que la pestaña', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  const { id, ronda } = await buscarRonda(request, (r) => r.my_team_won === false && r.max_advantage >= 1)
  await page.goto(`/partidas/${id}#ronda-${ronda.number + 1}`)
  const activa = page.locator('#rondas .round-tab.active')
  await expect(activa.locator('.n')).toHaveText(ronda.label)
  await expect(activa.locator('.marca-tirada')).toHaveText(`+${ronda.max_advantage}`)

  const miEquipo = ronda.players.find((p) => p.is_me).team_index
  const mios = ronda.players.filter((p) => p.team_index === miEquipo).length
  await expect(tiraDe(page).locator('li').first()).toHaveText(`${mios}v${ronda.players.length - mios}`)

  const pasos = await pasosDe(page)
  const fin = pasos.findIndex(([a, b]) => !a || !b)
  const conDuelo = pasos.slice(1, fin === -1 ? undefined : fin)
  expect(Math.max(...conDuelo.map(([a, b]) => a - b))).toBe(ronda.max_advantage)
  await expect(tiraDe(page).locator('li').nth(1)).toHaveText(/^\d+v\d+ \d+ s$/)
  expect(errores).toEqual([])
})

test('a 375 px la tira se lee entera y la página no se desplaza de costado', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  await page.setViewportSize({ width: 375, height: 844 })
  const { id, ronda } = await buscarRonda(request, (r) => r.events.filter((e) => e.kind === 'Kill').length >= 5)
  await page.goto(`/partidas/${id}#ronda-${ronda.number + 1}`)
  await expect(tiraDe(page).locator('li').last()).toBeVisible()
  expect(await tiraDe(page).locator('li').count()).toBeGreaterThanOrEqual(5)

  const afuera = await tiraDe(page).evaluate((tira) => {
    const panel = tira.closest('.panel')
    const borde = panel.getBoundingClientRect().right - parseFloat(getComputedStyle(panel).paddingRight)
    return [...tira.children].filter((li) => li.getBoundingClientRect().right > borde + 0.5).length
  })
  expect(afuera).toBe(0)
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0)
  expect(errores).toEqual([])
})

test('una ronda sin eventos no tiene tira', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  const { id, datos } = await buscarRonda(request, () => true)
  const [primera, ...resto] = datos.rounds
  await page.route(`**/api/matches/${id}/`, (ruta) =>
    ruta.fulfill({ json: { ...datos, rounds: [{ ...primera, events: [] }, ...resto] } }),
  )
  await page.goto(`/partidas/${id}#ronda-${primera.number + 1}`)
  await expect(page.getByText('Esta ronda no registró eventos en el feed.')).toBeVisible()
  await expect(tiraDe(page)).toHaveCount(0)
  expect(errores).toEqual([])
})
