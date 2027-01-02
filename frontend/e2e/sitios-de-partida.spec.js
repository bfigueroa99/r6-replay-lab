import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 173. La ultima partida de seed_demo (Bank) trae los tres casos: un sitio
// con 15 rondas de antes, uno con 12 y otro que solo se jugo en ella.

const panelDe = (page) =>
  page.locator('section.panel', { has: page.getByRole('heading', { name: 'Sitios de esta partida', exact: true }) })

async function ultimaPartida(request) {
  const { matches } = await (await request.get('/api/matches/?limit=1')).json()
  return matches[0].id
}

test('el detalle compara cada sitio de la partida con tu historial ahí', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  await page.goto(`/partidas/${await ultimaPartida(request)}`)
  const panel = panelDe(page)
  const celdas = (sitio, lado) =>
    panel.locator('tbody tr', { hasText: sitio }).filter({ hasText: lado }).locator('td')

  await expect(panel.locator('tbody tr')).toHaveCount(4)
  await expect(celdas('A Executive, A Archives', 'Ataque')).toHaveText(
    ['A Executive, A Archives', 'Ataque', '2', '2', '0', '100% de 15'],
  )
  await expect(celdas('A Executive, A Archives', 'Defensa').last()).toHaveText('0% de 12*')
  for (const lado of ['Ataque', 'Defensa']) {
    await expect(celdas('A Vault, A Gold Partition', lado).last()).toHaveText('—')
  }
  await expect(panel).toContainText('en Bank, sin contar esta partida')
  await expect(panel).toContainText('* menos de 15 rondas jugadas: el winrate puede ser varianza.')
  await expect(panel).toContainText('— es la primera vez que juegas ese sitio de ese lado')
  expect(errores).toEqual([])
})

test('una partida sin sitio en ninguna ronda no muestra el panel', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  const id = await ultimaPartida(request)
  await page.route(`**/api/matches/${id}/`, async (ruta) => {
    const respuesta = await ruta.fetch()
    const datos = await respuesta.json()
    await ruta.fulfill({ response: respuesta, json: { ...datos, sites: { ...datos.sites, rows: [] } } })
  })
  await page.goto(`/partidas/${id}`)
  await expect(page.getByRole('heading', { name: /^Contra tu media en/ })).toBeVisible()
  await expect(panelDe(page)).toHaveCount(0)
  expect(errores).toEqual([])
})
