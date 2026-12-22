import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

/**
 * El vigilante de consola es la puerta de todos los e2e: estos tests fijan que
 * no se trague errores reales y que no invente uno cuando la propia prueba se
 * va de la pagina con requests en vuelo (la QA de la 138 vio caer un e2e por
 * `ERR_ABORTED` de requests que corto el `goto` siguiente). Ninguno depende de
 * los numeros del seed: las requests se fuerzan con `page.route`.
 */

const FILTROS = '**/api/filters/**'

test.afterEach(async ({ page }) => {
  await page.unrouteAll({ behavior: 'ignoreErrors' })
})

test('una request cortada por navegar no cuenta como error', async ({ page }) => {
  const errores = vigilarConsola(page)
  let avisar
  const navegoAPartidas = new Promise((resolve) => {
    avisar = resolve
  })
  page.on('request', (request) => {
    if (request.isNavigationRequest() && request.url().endsWith('/partidas')) avisar()
  })
  let retenida = false
  await page.route(FILTROS, async (route) => {
    // solo la de /operadores: la de /partidas tiene que llegar
    if (retenida) return route.continue()
    retenida = true
    // la request queda en vuelo hasta que la prueba navega a otra pagina,
    // y recien ahi se corta, como lo hace Chromium con el documento viejo
    await navegoAPartidas
    await route.abort('aborted').catch(() => {})
  })

  const pedida = page.waitForRequest(FILTROS)
  await page.goto('/operadores')
  await pedida
  await page.goto('/partidas')
  await page.waitForLoadState('networkidle')

  expect(retenida).toBe(true)
  expect(errores).toEqual([])
})

test('una request abortada sin navegar sigue contando', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.route(FILTROS, (route) => route.abort('aborted'))

  await page.goto('/operadores')

  await expect
    .poll(() => errores.filter((e) => e.startsWith('request fallida:') && e.includes('/api/filters/')))
    .toEqual([expect.stringContaining('(net::ERR_ABORTED)')])
})

test('un 500 de la api sigue contando', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.route(FILTROS, (route) => route.fulfill({ status: 500, body: '{}' }))

  await page.goto('/operadores')

  // el texto exacto lo pone el navegador ("Failed to load resource: ... 500")
  await expect.poll(() => errores.some((e) => e.includes('500'))).toBe(true)
})
