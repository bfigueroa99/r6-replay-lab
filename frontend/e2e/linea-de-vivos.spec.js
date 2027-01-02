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
  await expect(tiraDe(page).locator('li').nth(1)).toHaveText(/^\d+v\d+ \d+s$/)
  expect(errores).toEqual([])
})

test('a 375 px una ronda con diez salidas se lee entera y la página no se desplaza de costado', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  await page.setViewportSize({ width: 375, height: 844 })
  // las rondas del seed son cortas: la tira mas larga posible (5v5 hasta 1v0) entra por la ruta
  const { id, datos } = await buscarRonda(request, () => true)
  const [primera, ...resto] = datos.rounds
  const molde = primera.players.find((p) => p.is_me)
  const players = Array.from({ length: 10 }, (_, i) => ({
    ...molde, username: `Jugador${i}`, player_id: null, is_me: i === 0, team_index: i < 5 ? 0 : 1,
  }))
  const caen = [5, 1, 6, 2, 7, 3, 8, 4, 9]
  const events = caen.map((i, order) => ({
    order, kind: 'Kill', actor: `Jugador${i < 5 ? 9 : 0}`, target: `Jugador${i}`, clock: 80 - order * 5,
    clock_raw: `0:${80 - order * 5}`, elapsed: 100 + order * 5, headshot: false, traded: false,
  }))
  await page.route(`**/api/matches/${id}/`, (ruta) =>
    ruta.fulfill({ json: { ...datos, rounds: [{ ...primera, players, events }, ...resto] } }),
  )
  await page.goto(`/partidas/${id}#ronda-${primera.number + 1}`)
  await expect(tiraDe(page).locator('li')).toHaveText([
    '5v5', '5v4 100s', '4v4 105s', '4v3 110s', '3v3 115s', '3v2 120s', '2v2 125s', '2v1 130s', '1v1 135s', '1v0 140s',
  ])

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
