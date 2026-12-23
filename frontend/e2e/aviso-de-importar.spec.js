import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 153: el aviso de importar queda fijo abajo hasta que se cierra. Mientras
// tanto no puede esconder lo que tiene el foco (WCAG 2.4.11) ni perder el boton
// Cerrar, y las dos cosas dependen de lo largo que sea el texto.

const VACIO = 'No había partidas nuevas para importar.'
// un tramo largo sin espacios, como la ruta que trae un OSError de Windows
const ERROR_LARGO =
  "OSError: [WinError 1117] No se pudo leer: 'D:\\\\Juegos\\\\Ubisoft\\\\Ubisoft_Game_Launcher\\\\games\\\\" +
  "RainbowSixSiege\\\\MatchReplay\\\\Match-2026-08-05_20-11-03-123'"

async function importarConError(page, error) {
  await page.route('**/api/import/', (route) =>
    route.fulfill({ json: { running: false, origin: 'manual', total: 0, done: 0, current: '', count: 0, errors: 0, error } }),
  )
}

async function apretarImportar(page, texto) {
  const importar = page.locator('.topbar').getByRole('button', { name: 'Importar replays' })
  await importar.click()
  await expect(page.getByRole('status')).toHaveText(texto)
  await expect(importar).toBeFocused()
}

/** Recorre la pagina con Tab hasta el aviso y devuelve lo que quedo tapado entero. */
async function tapadosPorElAviso(page) {
  const tapados = []
  let recorridos = 0
  for (; recorridos < 300; recorridos += 1) {
    await page.keyboard.press('Tab')
    const paso = await page.evaluate(() => {
      const el = document.activeElement
      const aviso = document.querySelector('.aviso-flotante')
      if (aviso.contains(el)) return { fin: true }
      const a = aviso.getBoundingClientRect()
      const e = el.getBoundingClientRect()
      const tapado = e.top >= a.top && e.bottom <= a.bottom && e.left >= a.left && e.right <= a.right
      return { fin: false, tapado: tapado ? `${el.textContent.trim()} (y=${Math.round(e.top)})` : null }
    })
    if (paso.fin) break
    if (paso.tapado) tapados.push(paso.tapado)
  }
  // si el recorrido no paso por la pagina, "nada tapado" no diria nada
  expect(recorridos).toBeGreaterThan(20)
  expect(recorridos).toBeLessThan(300)
  return tapados
}

for (const [ancho, alto, ruta, error] of [
  [1280, 800, '/', null],
  [390, 700, '/', null],
  [390, 700, '/partidas', null],
  [390, 700, '/partidas', ERROR_LARGO],
]) {
  test.describe(`a ${ancho} px`, () => {
    test.use({ viewport: { width: ancho, height: alto } })

    test(`el aviso ${error ? 'largo' : 'corto'} no tapa el foco en ${ruta}`, async ({ page }) => {
      const errores = vigilarConsola(page)
      if (error) await importarConError(page, error)
      await page.goto(ruta)
      await expect(page.locator('main table tbody tr').first()).toBeVisible()
      await apretarImportar(page, error ? `Error al importar: ${error}` : VACIO)

      expect(await tapadosPorElAviso(page)).toEqual([])
      expect(errores).toEqual([])
    })
  })
}

for (const ancho of [390, 1280]) {
  test.describe(`a ${ancho} px`, () => {
    test.use({ viewport: { width: ancho, height: 700 } })

    test('un error con una ruta larga se lee entero y se cierra con el mouse', async ({ page }) => {
      const errores = vigilarConsola(page)
      await importarConError(page, ERROR_LARGO)
      await page.goto('/')
      await expect(page.locator('h1')).toBeVisible()
      await apretarImportar(page, `Error al importar: ${ERROR_LARGO}`)

      const aviso = page.locator('.aviso-flotante')
      const cerrar = page.getByRole('button', { name: 'Cerrar el aviso' })
      const cajas = await Promise.all([aviso, page.getByRole('status'), cerrar].map((l) => l.boundingBox()))
      const [tarjeta, texto, boton] = cajas
      expect(tarjeta.x).toBeGreaterThanOrEqual(0)
      expect(tarjeta.x + tarjeta.width).toBeLessThanOrEqual(ancho)
      expect(boton.x + boton.width).toBeLessThanOrEqual(tarjeta.x + tarjeta.width)
      expect(texto.x + texto.width).toBeLessThanOrEqual(boton.x)

      await cerrar.click()
      await expect(page.getByRole('status')).toHaveText('')
      // al cerrar, la pagina no se queda con el hueco del aviso
      await expect.poll(() => page.evaluate(() => getComputedStyle(document.body).paddingBottom)).toBe('0px')
      expect(errores).toEqual([])
    })
  })
}

test('mientras importa, el boton dice el avance, conserva el foco y no manda otro POST', async ({ page }) => {
  const errores = vigilarConsola(page)
  const fin = { running: false, origin: 'manual', total: 10, done: 10, current: '', count: 3, errors: 2, error: '' }
  let job = fin
  let posts = 0
  await page.route('**/api/import/', (route) => {
    posts += 1
    job = { ...fin, running: true, done: 2, current: 'Match-3', count: 0, errors: 0 }
    return route.fulfill({ json: job })
  })
  await page.route('**/api/import/progress/', (route) => route.fulfill({ json: job }))
  await page.goto('/')
  await expect(page.locator('h1')).toBeVisible()

  await page.locator('.topbar').getByRole('button', { name: 'Importar replays' }).click()
  const importar = page.locator('.topbar').getByRole('button', { name: 'Importando 3 de 10' })
  await expect(importar).toBeFocused()
  await expect(importar).toHaveAttribute('aria-disabled', 'true')
  // el boton ya no es `disabled`: lo que frena el segundo POST es que no tiene onClick
  await page.keyboard.press('Enter')
  await page.keyboard.press('Space')
  await importar.click({ force: true })

  job = fin
  await expect(page.getByRole('status')).toHaveText(
    'Se importaron 3 partidas nuevas. 2 con error: el detalle está en Datos.',
  )
  expect(posts).toBe(1)
  await expect(page.locator('.topbar').getByRole('button', { name: 'Importar replays' })).toBeFocused()
  expect(errores).toEqual([])
})
