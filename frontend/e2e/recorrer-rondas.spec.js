import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 168: abrir una ronda del buscador y pasar a la siguiente sin volver a la lista.
// Excluye partidas sobre la base del e2e y las devuelve, como partidas-excluidas.spec.js.

const rondas = async (page, params = {}) =>
  (await page.request.get('/api/rounds/', { params: { limit: 200, ...params } })).json()

const excluidas = new Set()
const excluir = async (request, id, excluded) => {
  if (excluded) excluidas.add(id)
  const respuesta = await request.post(`/api/matches/${id}/exclude/`, { data: { excluded } })
  expect(respuesta.ok()).toBe(true)
}

test.afterEach(async ({ request }) => {
  for (const id of excluidas) await excluir(request, id, false)
  excluidas.clear()
})

const barra = (page) => page.getByRole('navigation', { name: 'Rondas encontradas' })
const enlace = (page, name) => barra(page).getByRole('link', { name, exact: true })
const texto = (page) => barra(page).locator('p')
const activa = (page) => page.locator('#rondas .round-tab.active .n')

test('recorre con Enter, tambien a otra partida, y el foco sigue en el enlace', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { rounds, total } = await rondas(page, { kind: 'apertura-perdida' })
  // sin un cambio de partida entre la 2 y la 5 la prueba no veria el foco que se pierde
  expect(new Set(rounds.slice(1, 5).map((r) => r.match_id)).size).toBeGreaterThan(1)

  await page.goto('/rondas/apertura-perdida')
  await page.locator('tbody tr').nth(1).getByRole('link').click()
  await expect(texto(page)).toHaveText(`Perdiste la apertura · 2 de ${total}: R${rounds[1].number + 1}`)
  await enlace(page, 'Ronda siguiente').focus()
  for (const i of [2, 3, 4]) {
    await page.keyboard.press('Enter')
    await expect(texto(page)).toHaveText(`Perdiste la apertura · ${i + 1} de ${total}: R${rounds[i].number + 1}`)
    await expect(page).toHaveURL(new RegExp(`/partidas/${rounds[i].match_id}\\?`))
    await expect(activa(page)).toHaveText(`R${rounds[i].number + 1}`)
    await expect(enlace(page, 'Ronda siguiente')).toBeFocused()
  }
  // la barra de arriba es fija: a la vista no alcanza, tiene que quedar debajo de ella
  await expect(barra(page)).toBeInViewport({ ratio: 1 })
  const fija = await page.locator('.topbar').boundingBox()
  expect((await barra(page).boundingBox()).y).toBeGreaterThanOrEqual(fija.y + fija.height)

  // moverse a mano cambia la pestaña y no desde donde se cuenta
  const lugar = await texto(page).textContent()
  const antes = await activa(page).textContent()
  await page.keyboard.press(antes === 'R7' ? 'ArrowLeft' : 'ArrowRight')
  await expect(activa(page)).not.toHaveText(antes)
  await expect(texto(page)).toHaveText(lugar)

  await page.reload()
  await expect(texto(page)).toHaveText(lugar)
  await expect(activa(page)).toHaveText(antes)

  expect(errores).toEqual([])
})

test('en la primera y en la ultima el enlace que sobra no esta y el foco va al texto', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { total } = await rondas(page, { kind: 'apertura-perdida' })

  await page.goto('/rondas/apertura-perdida')
  await page.locator('tbody tr').nth(1).getByRole('link').click()
  await enlace(page, 'Ronda anterior').focus()
  await page.keyboard.press('Enter')
  await expect(texto(page)).toContainText(`· 1 de ${total}:`)
  await expect(enlace(page, 'Ronda anterior')).toHaveCount(0)
  await expect(texto(page)).toBeFocused()

  await enlace(page, 'Volver a la lista').click()
  await page.locator('tbody tr').nth(total - 2).getByRole('link').click()
  await enlace(page, 'Ronda siguiente').focus()
  await page.keyboard.press('Enter')
  await expect(texto(page)).toContainText(`· ${total} de ${total}:`)
  await expect(enlace(page, 'Ronda siguiente')).toHaveCount(0)
  await expect(texto(page)).toBeFocused()

  expect(errores).toEqual([])
})

test('recargar y Atras no mueven el foco a la barra', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { rounds, total } = await rondas(page, { kind: 'apertura-perdida' })
  // el paso va a otra partida: asi Atras vuelve a montar el detalle, como al recargar
  const i = rounds.findIndex((r, k) => k > 0 && rounds[k + 1] && rounds[k + 1].match_id !== r.match_id)
  const enBody = () => page.evaluate(() => document.activeElement === document.body)

  await page.goto('/rondas/apertura-perdida')
  await page.locator('tbody tr').nth(i - 1).getByRole('link').click()
  for (const lugar of [i + 1, i + 2]) {
    await enlace(page, 'Ronda siguiente').click()
    await expect(texto(page)).toContainText(`· ${lugar} de ${total}:`)
    await expect(enlace(page, 'Ronda siguiente')).toBeFocused()
  }

  // las dos entradas del historial guardan el paso con que se llego
  await page.reload()
  await expect(texto(page)).toContainText(`· ${i + 2} de ${total}:`)
  expect(await enBody()).toBe(true)
  await page.goBack()
  await expect(texto(page)).toContainText(`· ${i + 1} de ${total}:`)
  expect(await enBody()).toBe(true)

  expect(errores).toEqual([])
})

test('pasa de la 50 a la 51 y vuelve a la segunda pagina con lo elegido', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { rounds, total } = await rondas(page, { side: 'Attack', result: 'ganada' })
  expect(total).toBeGreaterThan(51)

  await page.goto('/rondas?side=Attack')
  await page.getByLabel('Resultado').selectOption('ganada')
  await expect(page.getByText(`${total} rondas.`, { exact: true })).toBeVisible()
  await page.locator('tbody tr').nth(49).getByRole('link').click()
  await expect(texto(page)).toContainText(`Todas tus rondas · 50 de ${total}:`)
  await enlace(page, 'Ronda siguiente').click()
  await expect(texto(page)).toHaveText(`Todas tus rondas · 51 de ${total}: R${rounds[50].number + 1}`)

  // tras recargar, App lee los filtros de la URL recien al volver: la pagina no se puede perder
  await page.reload()
  const segundaPagina = async () => {
    await enlace(page, 'Volver a la lista').click()
    await expect(page).toHaveURL(/\/rondas\?side=Attack$/)
    await expect(page.getByText(`51–${Math.min(100, total)} de ${total}`)).toBeVisible()
    await expect(page.getByLabel('Lado')).toHaveValue('Attack')
    await expect(page.getByLabel('Resultado')).toHaveValue('ganada')
  }
  await segundaPagina()

  // con otros filtros puestos despues, Atras al detalle y volver da la misma pagina
  await page.getByLabel('Lado').selectOption('')
  await expect(page).toHaveURL(/\/rondas$/)
  await page.goBack()
  await expect(texto(page)).toContainText(`· 51 de ${total}:`)
  await segundaPagina()
  await expect(page.locator('tbody tr').first().getByRole('link')).toHaveAttribute('href', /[?&]lugar=51&/)

  expect(errores).toEqual([])
})

test('volver a una lista sin filtros no hereda los de otra pagina', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { rounds, total } = await rondas(page, { kind: 'apertura-perdida' })

  await page.goto('/duelos?side=Attack')
  await expect(page.getByLabel('Lado')).toHaveValue('Attack')
  await page.waitForLoadState('networkidle')
  // por dentro de la app: un goto la recargaria y borraria el filtro que se podria heredar
  await page.evaluate(
    ([id, n]) => {
      window.history.pushState({}, '', `/partidas/${id}?rondas=apertura-perdida&lugar=1#ronda-${n}`)
      window.dispatchEvent(new PopStateEvent('popstate', { state: {} }))
    },
    [rounds[0].match_id, rounds[0].number + 1],
  )
  await expect(texto(page)).toContainText(`· 1 de ${total}:`)
  await enlace(page, 'Volver a la lista').click()
  await expect(page).toHaveURL(/\/rondas\/apertura-perdida$/)
  await expect(page.getByLabel('Lado')).toHaveValue('')
  await expect(page.locator('tbody tr')).toHaveCount(total)

  expect(errores).toEqual([])
})

test('una partida excluida entre medio no deja la pagina en error', async ({ page, request }) => {
  const errores = vigilarConsola(page)
  const { rounds, total } = await rondas(page, { kind: 'apertura-perdida' })
  const nueva = rounds[0].match_id
  const menos = rounds.filter((r) => r.match_id === nueva).length
  const i = rounds.findIndex((r, k) => r.match_id !== nueva && rounds[k + 1] && rounds[k + 1].match_id !== r.match_id)
  const actual = rounds[i]

  await page.goto(`/partidas/${actual.match_id}?rondas=apertura-perdida&lugar=${i + 1}#ronda-${actual.number + 1}`)
  await expect(texto(page)).toContainText(`· ${i + 1} de ${total}:`)

  // se excluye una mas nueva: la lista se corre y el recorrido sigue desde la misma ronda
  await excluir(request, nueva, true)
  await page.reload()
  await expect(texto(page)).toContainText(`· ${i + 1 - menos} de ${total - menos}: R${actual.number + 1}`)
  await enlace(page, 'Ronda siguiente').click()
  await expect(texto(page)).toContainText(`· ${i + 2 - menos} de ${total - menos}: R${rounds[i + 1].number + 1}`)

  // se excluye la que se esta mirando: la barra lo dice y el detalle sigue
  await excluir(request, rounds[i + 1].match_id, true)
  await page.reload()
  await expect(texto(page)).toHaveText('Esta ronda ya no está en la lista.')
  await expect(enlace(page, 'Ronda siguiente')).toHaveCount(0)
  await expect(activa(page)).toHaveText(`R${rounds[i + 1].number + 1}`)
  await enlace(page, 'Volver a la lista').click()
  await expect(page.locator('h1')).toHaveText('Rondas')

  expect(errores).toEqual([])
})

test('sin una busqueda valida el detalle es el de siempre', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { rounds } = await rondas(page)
  const pedidos = []
  page.on('request', (r) => r.url().includes('/api/rounds/') && pedidos.push(r.url()))
  for (const query of ['', '?rondas=nada&lugar=1', '?rondas=todas&lugar=0']) {
    await page.goto(`/partidas/${rounds[0].match_id}${query}#ronda-2`)
    await expect(activa(page)).toHaveText('R2')
    await expect(barra(page)).toHaveCount(0)
  }
  expect(pedidos).toEqual([])
  expect(errores).toEqual([])
})
