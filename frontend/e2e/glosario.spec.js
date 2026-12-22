import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 156 (WCAG 3.1.3): los terminos de juego tienen una definicion a la
// que se llega desde la tarjeta que los usa.

test('el glosario abre con su titulo y sus terminos', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.goto('/glosario')
  await expect(page.getByRole('heading', { level: 1, name: 'Glosario' })).toBeVisible()
  await expect(page.locator('dl dt')).toHaveCount(8)
  await expect(page.locator('dl dd')).toHaveCount(8)
  await expect(page.locator('dt#kst')).toHaveText('KST')
  await expect(page).toHaveTitle('Glosario · R6 Replay Lab')

  expect(errores).toEqual([])
})

test('desde la tarjeta KST se llega a su definicion', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.goto('/')
  await page.getByRole('link', { name: 'Qué es KST' }).click()
  await expect(page).toHaveURL(/\/glosario#kst$/)
  const termino = page.locator('dt#kst')
  await expect(termino).toBeFocused()
  await expect(termino).toBeInViewport()

  expect(errores).toEqual([])
})

test('las tarjetas de apertura y sin trade tambien enlazan al glosario', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.goto('/')
  await expect(page.getByRole('link', { name: 'Qué es Duelos de apertura' })).toHaveAttribute(
    'href',
    '/glosario#apertura',
  )
  await page.getByRole('link', { name: 'Qué es Muertes sin trade' }).click()
  await expect(page.locator('dt#sin-trade')).toBeFocused()

  expect(errores).toEqual([])
})

test('Ajustes enlaza al glosario', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.goto('/ajustes')
  await page.getByRole('link', { name: 'Glosario de métricas' }).click()
  await expect(page).toHaveURL(/\/glosario$/)
  await expect(page.getByRole('heading', { level: 1, name: 'Glosario' })).toBeVisible()

  expect(errores).toEqual([])
})

test('un ancla mal escrita no rompe el glosario', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.goto('/glosario#%E0')
  await expect(page.getByRole('heading', { level: 1, name: 'Glosario' })).toBeVisible()
  await expect(page.locator('dl dt')).toHaveCount(8)

  expect(errores).toEqual([])
})
