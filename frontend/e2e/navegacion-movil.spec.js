import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 155: bajo 600 px las 10 secciones se colapsan en un boton «Menú»
// (patron de boton de divulgacion: aria-expanded y aria-controls), para que el
// contenido empiece arriba. Sobre 600 px la barra no cambia.

const MOVIL = { width: 390, height: 844 }
const ESCRITORIO = { width: 1280, height: 900 }

test.describe('a 390 px', () => {
  test.use({ viewport: MOVIL })

  test('el menu se abre, navega y se cierra', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    await expect(page.locator('h1')).toBeVisible()

    const boton = page.getByRole('button', { name: 'Menú' })
    const lista = page.locator('#navegacion')
    await expect(boton).toHaveAttribute('aria-expanded', 'false')
    await expect(boton).toHaveAttribute('aria-controls', 'navegacion')
    await expect(lista).toBeHidden()

    await boton.click()
    await expect(boton).toHaveAttribute('aria-expanded', 'true')
    await expect(lista.getByRole('link')).toHaveCount(10)
    for (const enlace of await lista.getByRole('link').all()) await expect(enlace).toBeVisible()

    await lista.getByRole('link', { name: 'Duelos' }).click()
    await expect(page).toHaveURL(/\/duelos/)
    await expect(page.locator('h1')).toBeVisible()
    await expect(boton).toHaveAttribute('aria-expanded', 'false')
    await expect(lista).toBeHidden()

    expect(errores).toEqual([])
  })

  test('Escape cierra el menu y devuelve el foco al boton', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    await expect(page.locator('h1')).toBeVisible()

    const boton = page.getByRole('button', { name: 'Menú' })
    await boton.focus()
    await page.keyboard.press('Enter')
    await expect(boton).toHaveAttribute('aria-expanded', 'true')

    await page.keyboard.press('Tab')
    await expect(page.locator('#navegacion a').first()).toBeFocused()
    await page.keyboard.press('Escape')
    await expect(boton).toHaveAttribute('aria-expanded', 'false')
    await expect(boton).toBeFocused()
    await expect(page.locator('#navegacion')).toBeHidden()

    expect(errores).toEqual([])
  })

  test('elegir una seccion con el teclado deja el foco en el boton', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    await expect(page.locator('h1')).toBeVisible()

    const boton = page.getByRole('button', { name: 'Menú' })
    await boton.focus()
    await page.keyboard.press('Enter')
    await page.locator('#navegacion').getByRole('link', { name: 'Duelos' }).focus()
    await page.keyboard.press('Enter')
    await expect(page).toHaveURL(/\/duelos/)
    await expect(page.locator('#navegacion')).toBeHidden()
    // con el foco en el body, el Tab siguiente volvia a empezar desde arriba
    await expect(boton).toBeFocused()

    expect(errores).toEqual([])
  })

  test('tocar la seccion actual tambien cierra el menu', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/partidas')
    await expect(page.locator('h1')).toBeVisible()

    const boton = page.getByRole('button', { name: 'Menú' })
    await boton.click()
    await page.locator('#navegacion').getByRole('link', { name: 'Partidas' }).click()
    await expect(boton).toHaveAttribute('aria-expanded', 'false')
    await expect(page.locator('#navegacion')).toBeHidden()

    expect(errores).toEqual([])
  })

  test('el titulo empieza arriba', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    const titulo = page.locator('h1')
    await expect(titulo).toBeVisible()
    const caja = await titulo.boundingBox()
    expect(caja.y).toBeLessThan(160)

    expect(errores).toEqual([])
  })
})

test.describe('en un telefono apaisado (568x320)', () => {
  test.use({ viewport: { width: 568, height: 320 } })

  test('la ultima seccion del menu abierto se alcanza', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    await expect(page.locator('h1')).toBeVisible()

    await page.getByRole('button', { name: 'Menú' }).click()
    // la barra es sticky: si la lista abierta mide mas que la ventana, lo de
    // abajo no se alcanza desplazando la pagina
    const ultimo = page.locator('#navegacion').getByRole('link', { name: 'Ajustes' })
    await ultimo.scrollIntoViewIfNeeded()
    await expect(ultimo).toBeInViewport()
    await ultimo.click()
    await expect(page).toHaveURL(/\/ajustes/)

    expect(errores).toEqual([])
  })
})

test.describe('a 1280 px', () => {
  test.use({ viewport: ESCRITORIO })

  test('no hay boton de menu y se ven las 10 secciones', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    await expect(page.locator('h1')).toBeVisible()

    await expect(page.getByRole('button', { name: 'Menú' })).toBeHidden()
    const enlaces = page.getByRole('navigation', { name: 'Secciones' }).getByRole('link')
    await expect(enlaces).toHaveCount(10)
    for (const enlace of await enlaces.all()) await expect(enlace).toBeVisible()

    expect(errores).toEqual([])
  })

  test('las 9 tarjetas del Inicio no dejan una fila medio vacia', async ({ page }) => {
    const errores = vigilarConsola(page)
    await page.goto('/')
    const tarjetas = page.locator('.kpis-9 > .stat')
    await expect(tarjetas).toHaveCount(9)

    const ys = await tarjetas.evaluateAll((els) => els.map((el) => Math.round(el.getBoundingClientRect().top)))
    const filas = new Map()
    for (const y of ys) filas.set(y, (filas.get(y) ?? 0) + 1)
    const largos = [...filas.values()]
    const mayor = Math.max(...largos)
    for (const largo of largos) expect(largo * 2).toBeGreaterThanOrEqual(mayor)

    expect(errores).toEqual([])
  })
})
