import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 159: todas tus rondas de un tipo, cada una con enlace a su lugar en la partida.

const rondas = async (page, params = {}) => (await page.request.get('/api/rounds/', { params })).json()

test('elegir un tipo lista sus rondas y la primera abre esa ronda', async ({ page }) => {
  const errores = vigilarConsola(page)
  const todas = await rondas(page)
  const datos = await rondas(page, { kind: 'apertura-perdida' })
  expect(datos.total).toBeGreaterThan(0)
  expect(datos.total).toBeLessThan(todas.total)

  await page.goto('/partidas')
  await page.getByRole('link', { name: 'Buscar rondas' }).click()
  await expect(page.locator('h1')).toHaveText('Rondas')
  await expect(page.getByRole('status').filter({ hasText: `${todas.total} rondas` })).toBeVisible()

  await page.getByLabel('Tipo de ronda').selectOption({ label: 'Perdiste la apertura' })
  await expect(page).toHaveURL(/\/rondas\/apertura-perdida$/)
  const cuenta = `${datos.total} rondas · ganaste el ${datos.winrate.toFixed(0)}% (${datos.won} de ${datos.decided}), pocas rondas.`
  await expect(page.getByText(cuenta, { exact: true })).toBeVisible()
  await expect(page.locator('tbody tr')).toHaveCount(datos.total)

  // el tipo vive en la URL: recargar no lo pierde
  await page.reload()
  await expect(page.getByLabel('Tipo de ronda')).toHaveValue('apertura-perdida')
  await expect(page.getByText(cuenta, { exact: true })).toBeVisible()

  const [primera] = datos.rounds
  await page.locator('tbody tr').first().getByRole('link').click()
  await expect(page).toHaveURL(
    new RegExp(`/partidas/${primera.match_id}\\?rondas=apertura-perdida&lugar=1#ronda-${primera.number + 1}$`),
  )
  await expect(page.locator('#rondas .round-tab.active .n')).toHaveText(`R${primera.number + 1}`)

  expect(errores).toEqual([])
})

test('el resultado se suma al tipo y Limpiar borra todo', async ({ page }) => {
  const errores = vigilarConsola(page)
  const perdidas = await rondas(page, { kind: 'apertura-perdida', side: 'Defense', result: 'perdida' })
  const todas = await rondas(page)

  await page.goto('/rondas?side=Defense')
  // cambiar de tipo no puede perder ni los filtros de la URL ni el resultado elegido antes
  await page.getByLabel('Resultado').selectOption('perdida')
  await page.getByLabel('Tipo de ronda').selectOption('apertura-perdida')
  await expect(page).toHaveURL(/\/rondas\/apertura-perdida\?side=Defense$/)
  await expect(page.getByText(`${perdidas.total} rondas.`, { exact: true })).toBeVisible()
  await expect(page.locator('tbody tr')).toHaveCount(perdidas.total)

  await page.getByRole('button', { name: 'Limpiar' }).click()
  await expect(page).toHaveURL(/\/rondas$/)
  await expect(page.getByLabel('Tipo de ronda')).toHaveValue('')
  await expect(page.getByLabel('Resultado')).toHaveValue('')
  await expect(page.getByText(new RegExp(`^${todas.total} rondas`))).toBeVisible()

  expect(errores).toEqual([])
})

test('las paginas avanzan y cambiar de busqueda vuelve a la primera', async ({ page }) => {
  const errores = vigilarConsola(page)
  const segunda = await rondas(page, { offset: 50 })
  expect(segunda.total).toBeGreaterThan(100)

  await page.goto('/rondas')
  await expect(page.locator('tbody tr')).toHaveCount(50)
  await page.getByRole('button', { name: 'Siguientes' }).click()
  await expect(page.getByText(`51–100 de ${segunda.total}`)).toBeVisible()
  const [fila] = segunda.rounds
  await expect(page.locator('tbody tr').first().getByRole('link')).toHaveAttribute(
    'href',
    `/partidas/${fila.match_id}?rondas=todas&lugar=51#ronda-${fila.number + 1}`,
  )

  // el lado no filtra partidas, pero si rondas: tiene que reiniciar la pagina igual
  await page.getByLabel('Lado').selectOption('Attack')
  await expect(page.getByText(/^1–50 de /)).toBeVisible()

  expect(errores).toEqual([])
})

test('paginar con el teclado no suelta el foco en los bordes', async ({ page }) => {
  const errores = vigilarConsola(page)
  const { total } = await rondas(page)
  const ultima = Math.ceil(total / 50) - 1
  expect(ultima).toBeGreaterThan(1)
  const rango = (n) => page.getByText(`${n * 50 + 1}–${Math.min((n + 1) * 50, total)} de ${total}`, { exact: true })
  const filas = page.locator('tbody tr')
  const enLaUltima = total - ultima * 50

  await page.goto('/rondas')
  await expect(rango(0)).toBeVisible()
  const anteriores = page.getByRole('button', { name: 'Anteriores' })
  const siguientes = page.getByRole('button', { name: 'Siguientes' })

  await siguientes.focus()
  for (let n = 1; n <= ultima; n++) {
    await page.keyboard.press('Enter')
    await expect(rango(n)).toBeVisible()
  }
  await expect(filas).toHaveCount(enLaUltima)
  await expect(siguientes).toBeFocused()
  await expect(siguientes).toHaveAttribute('aria-disabled', 'true')
  await page.keyboard.press('Enter')
  await expect(rango(ultima)).toBeVisible()
  await expect(filas).toHaveCount(enLaUltima)

  await anteriores.focus()
  for (let n = ultima - 1; n >= 0; n--) {
    await page.keyboard.press('Enter')
    await expect(rango(n)).toBeVisible()
  }
  await expect(filas).toHaveCount(50)
  await expect(anteriores).toBeFocused()
  await expect(anteriores).toHaveAttribute('aria-disabled', 'true')
  await page.keyboard.press('Enter')
  await expect(rango(0)).toBeVisible()
  await expect(siguientes).toHaveAttribute('aria-disabled', 'false')

  expect(errores).toEqual([])
})

test('un total multiplo de la pagina no deja una pagina vacia', async ({ page }) => {
  const errores = vigilarConsola(page)
  let total = 100
  await page.route('**/api/rounds/?*', async (ruta) => {
    const respuesta = await ruta.fetch()
    await ruta.fulfill({ response: respuesta, json: { ...(await respuesta.json()), total } })
  })
  const siguientes = page.getByRole('button', { name: 'Siguientes' })

  await page.goto('/rondas')
  await siguientes.focus()
  await page.keyboard.press('Enter')
  await expect(page.getByText('51–100 de 100', { exact: true })).toBeVisible()
  await expect(siguientes).toHaveAttribute('aria-disabled', 'true')

  total = 50
  await page.goto('/rondas')
  await expect(page.locator('tbody tr')).toHaveCount(50)
  await expect(siguientes).toHaveCount(0)

  expect(errores).toEqual([])
})

test('un tipo inventado muestra todas y uno sin rondas lo dice', async ({ page }) => {
  const errores = vigilarConsola(page)
  const todas = await rondas(page)
  await page.goto('/rondas/no-existe')
  await expect(page.getByLabel('Tipo de ronda')).toHaveValue('')
  await expect(page.getByText(new RegExp(`^${todas.total} rondas`))).toBeVisible()

  // seed_demo no tiene ninguna ronda de 3 bajas
  await page.getByLabel('Tipo de ronda').selectOption('tres-bajas')
  await expect(page.getByText('Ninguna ronda con estos filtros. Cambia alguno o usa Limpiar.')).toBeVisible()
  await expect(page.getByText('0 rondas.', { exact: true })).toBeVisible()

  expect(errores).toEqual([])
})

// La respuesta anterior sigue en pantalla hasta que llega la nueva: si eran 0 rondas y ya no
// queda filtro, la pagina la leia como base vacia, desmontaba la barra por un render y quien
// elige con el teclado perdia el lugar (WCAG 2.4.3).
for (const [ruta, selector] of [
  ['/rondas/tres-bajas', 'Tipo de ronda'],
  // las partidas de seed_demo son de agosto de 2026: en los ultimos 7 dias no hay ninguna
  ['/rondas?days=7', 'Periodo'],
]) {
  test(`quitar en «${selector}» lo que dejaba 0 rondas no suelta el foco`, async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto(ruta)
    await expect(page.getByText('0 rondas.', { exact: true })).toBeVisible()
    const select = page.getByLabel(selector)
    await select.focus()
    await select.selectOption('')
    await expect(page.locator('tbody tr')).toHaveCount(50)
    await expect(select).toBeFocused()

    expect(errores).toEqual([])
  })
}
