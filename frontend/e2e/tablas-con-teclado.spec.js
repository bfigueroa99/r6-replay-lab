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
    // cambiar de ronda no reescribe el hash: lo que dice si cambio es la pestaña activa
    await expect(page.locator('#rondas .round-tab.active .n')).toHaveText('R1')

    expect(errores).toEqual([])
  })

  test('la matriz de duelos que desborda tambien se desplaza con las flechas', async ({ page, request }) => {
    const errores = vigilarConsola(page)
    const { matches } = await (await request.get('/api/matches/?limit=1')).json()
    await page.goto(`/partidas/${matches[0].id}#ronda-1`)
    await expect(page.locator('h1')).toBeVisible()
    const matrices = page.locator('.matriz-scroll')
    await expect(matrices.first()).toBeVisible()
    const estados = await matrices.evaluateAll((els) =>
      els.map((el) => ({
        desborda: el.scrollWidth > el.clientWidth + 1,
        tabindex: el.getAttribute('tabindex'),
        rol: el.getAttribute('role'),
      })),
    )
    // cada matriz que desborda es una region enfocable; la que entra, no
    for (const e of estados) {
      expect(e).toEqual(
        e.desborda
          ? { desborda: true, tabindex: '0', rol: 'region' }
          : { desborda: false, tabindex: null, rol: null },
      )
    }
    const ancha = page.locator('.matriz-scroll[role="region"]').first()
    await expect(ancha).toHaveAttribute('aria-label', /^Tabla: /)
    await ancha.focus()
    for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowRight')
    await expect.poll(() => ancha.evaluate((el) => el.scrollLeft)).toBeGreaterThan(0)
    await expect(page.locator('#rondas .round-tab.active .n')).toHaveText('R1')

    expect(errores).toEqual([])
  })

  // las paginas donde un panel tiene varias tablas con su h3 (medidas en la revision)
  for (const ruta of ['/companeros', '/operadores', '/duelos', '/coach']) {
    test(`las tablas de un mismo panel no se llaman igual en ${ruta}`, async ({ page }) => {
      const errores = vigilarConsola(page)
      await page.goto(ruta)
      await expect(page.locator('.table-wrap').first()).toBeVisible()
      const contar = () => page.locator('.panel').evaluateAll((els) => els.length)
      // los paneles llegan de a uno: se mide cuando su numero deja de cambiar
      let antes = -1
      await expect
        .poll(async () => {
          const ahora = await contar()
          const quieto = ahora === antes
          antes = ahora
          return quieto
        }, { intervals: [500] })
        .toBe(true)
      await expect(page.locator('.loading')).toHaveCount(0)
      const nombres = await page
        .locator('.table-wrap[role="region"], .matriz-scroll[role="region"]')
        .evaluateAll((els) => els.map((el) => el.getAttribute('aria-label')))
      expect(nombres.length).toBeGreaterThan(1)
      expect(new Set(nombres).size).toBe(nombres.length)

      expect(errores).toEqual([])
    })
  }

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

// QA de la 152: con el foco adentro, una tabla que deja de desbordar conserva su
// parada (si no, el foco caeria al body) y la suelta al salir.
test('la tabla enfocada que deja de desbordar no pierde el foco', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(page.locator('.table-wrap[role="region"]').first()).toBeVisible()
  // la region mas angosta es la que entra al ensanchar la ventana
  const indice = await page.locator('.table-wrap[role="region"]').evaluateAll((els) => {
    const anchos = els.map((el) => el.scrollWidth)
    return anchos.indexOf(Math.min(...anchos))
  })
  const tabla = page.locator('.table-wrap[role="region"]').nth(indice)
  await tabla.evaluate((el) => el.setAttribute('data-qa', 'enfocada'))
  const marcada = page.locator('[data-qa="enfocada"]')
  await marcada.focus()

  await page.setViewportSize({ width: 1280, height: 900 })
  await expect.poll(() => marcada.evaluate((el) => el.scrollWidth <= el.clientWidth + 1)).toBe(true)
  expect(await marcada.evaluate((el) => document.activeElement === el)).toBe(true)
  await expect(marcada).toHaveAttribute('tabindex', '0')

  await marcada.evaluate((el) => el.blur())
  await expect(marcada).not.toHaveAttribute('tabindex', '0')

  expect(errores).toEqual([])
})

test('una tabla que entra no suma parada de Tab', async ({ page }) => {
  const errores = vigilarConsola(page)
  await page.setViewportSize({ width: 1280, height: 900 })
  await page.goto('/operadores')
  await expect(page.locator('.table-wrap').first()).toBeVisible()
  const medir = () =>
    page.locator('.table-wrap').evaluateAll((els) =>
      els.map((el) => ({
        entra: el.scrollWidth <= el.clientWidth + 1,
        tabindex: el.getAttribute('tabindex'),
        rol: el.getAttribute('role'),
      })),
    )
  // los paneles llegan de a uno: se espera a que haya alguna tabla que entra
  await expect.poll(async () => (await medir()).filter((t) => t.entra).length).toBeGreaterThan(0)
  const queEntran = (await medir()).filter((t) => t.entra)
  for (const t of queEntran) expect(t).toEqual({ entra: true, tabindex: null, rol: null })

  expect(errores).toEqual([])
})
