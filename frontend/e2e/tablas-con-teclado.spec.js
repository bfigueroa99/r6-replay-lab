import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 152 (WCAG 2.1.1): una tabla que no entra en la pantalla se tiene que
// poder desplazar con el teclado. El contenedor se vuelve enfocable solo
// cuando desborda, asi las tablas que entran no suman paradas de Tab.

test.describe('a 390 px', () => {
  test.use({ viewport: { width: 390, height: 844 } })

  test('una tabla que desborda se desplaza con las flechas', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    const tabla = page.locator('.table-wrap[role="region"]').first()
    await expect(tabla).toBeVisible()
    await expect(tabla).toHaveAttribute('tabindex', '0')
    await expect(tabla).toHaveAttribute('aria-label', /^Tabla: /)

    await tabla.focus()
    for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowRight')
    await expect.poll(() => tabla.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0)
    for (let i = 0; i < 40; i++) await page.keyboard.press('ArrowLeft')
    await expect.poll(() => tabla.evaluate((el) => el.scrollLeft)).toBe(0)

    expect(errores).toEqual([])
  })

  test('en el detalle la flecha desplaza la tabla y no cambia de ronda', async ({ page, request }) => {
    const errores = vigilarConsola(page)
    const { matches } = await (await request.get('/api/matches/?limit=1')).json()
    await page.goto(`/partidas/${matches[0].id}#ronda-1`)
    await expect(page.locator('h1')).toBeVisible()
    const tabla = page.locator('.table-wrap[role="region"]').first()
    await expect(tabla).toBeVisible()

    await tabla.focus()
    await page.keyboard.press('ArrowRight')
    await page.keyboard.press('ArrowRight')
    await expect.poll(() => tabla.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0)
    expect(page.url()).toMatch(/#ronda-1$/)

    expect(errores).toEqual([])
  })

  test('el foco del contenedor se ve con un contorno de 2 px', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    const tabla = page.locator('.table-wrap[role="region"]').first()
    await expect(tabla).toBeVisible()
    // un Tab antes del focus() deja al navegador en modo teclado, que es
    // cuando aplica :focus-visible
    await page.keyboard.press('Tab')
    await tabla.focus()
    const borde = await tabla.evaluate((el) => {
      const estilo = getComputedStyle(el)
      return { ancho: estilo.outlineWidth, estilo: estilo.outlineStyle }
    })
    expect(borde).toEqual({ ancho: '2px', estilo: 'solid' })

    expect(errores).toEqual([])
  })
})

test('una tabla que entra no suma parada de Tab', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.setViewportSize({ width: 1280, height: 900 })
  await page.goto('/operadores')
  await expect(page.locator('.table-wrap').first()).toBeVisible()
  const tablas = await page.locator('.table-wrap').evaluateAll((els) =>
    els.map((el) => ({
      entra: el.scrollWidth <= el.clientWidth + 1,
      tabindex: el.getAttribute('tabindex'),
      rol: el.getAttribute('role'),
    })),
  )
  const queEntran = tablas.filter((t) => t.entra)
  expect(queEntran.length).toBeGreaterThan(0)
  for (const t of queEntran) expect(t).toEqual({ entra: true, tabindex: null, rol: null })

  expect(errores).toEqual([])
})
