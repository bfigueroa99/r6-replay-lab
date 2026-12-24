import fs from 'node:fs'

import { expect, test } from '@playwright/test'

import { vigilarConsola } from './consola.js'

// Ficha 170: el CSV de una lista paginada trae todo lo encontrado, no la pagina a la vista.

const rondas = async (page, params = {}) => (await page.request.get('/api/rounds/', { params })).json()

const boton = (page) => page.locator('.table-tools').getByRole('button')

async function bajar(page) {
  const [descarga] = await Promise.all([page.waitForEvent('download'), boton(page).click()])
  const texto = fs.readFileSync(await descarga.path(), 'utf-8')
  expect(texto.startsWith('\ufeff')).toBe(true)
  const [cabecera, ...filas] = texto.slice(1).split('\r\n').map((linea) => linea.split(';'))
  return { nombre: descarga.suggestedFilename(), filas: filas.map((f) => Object.fromEntries(cabecera.map((c, i) => [c, f[i]]))) }
}

const comoEnElArchivo = (ronda) => ({
  Cuándo: ronda.played_at.slice(0, 16).replace('T', ' '),
  Ronda: String(ronda.number + 1),
})

test('el CSV de Rondas trae todas las encontradas, en el orden de la lista', async ({ page }) => {
  const errores = vigilarConsola(page)
  const primeras = await rondas(page, { limit: 200 })
  const ultimas = await rondas(page, { limit: 200, offset: 200 })
  expect(primeras.total).toBeGreaterThan(200)

  await page.goto('/rondas')
  // desde la segunda pagina: el archivo no puede empezar en la que se ve
  await page.getByRole('button', { name: 'Siguientes' }).click()
  await expect(page.getByText(`51–100 de ${primeras.total}`)).toBeVisible()
  const { nombre, filas } = await bajar(page)

  expect(nombre).toMatch(/^rondas-\d{4}-\d\d-\d\d\.csv$/)
  const esperadas = [...primeras.rounds, ...ultimas.rounds].map(comoEnElArchivo)
  expect(esperadas).toHaveLength(primeras.total)
  expect(filas.map((f) => ({ Cuándo: f.Cuándo, Ronda: f.Ronda }))).toEqual(esperadas)
  await expect(boton(page)).toHaveText('Descargar CSV')

  expect(errores).toEqual([])
})

test('lleva el tipo, el resultado y los filtros puestos', async ({ page }) => {
  const errores = vigilarConsola(page)
  const busqueda = { side: 'Defense', kind: 'muerte-sin-trade', result: 'perdida' }
  const datos = await rondas(page, { ...busqueda, limit: 200 })
  expect(datos.total).toBeGreaterThan(50)
  expect(datos.total).toBeLessThanOrEqual(200)

  await page.goto('/rondas/muerte-sin-trade?side=Defense')
  await page.getByLabel('Resultado').selectOption('perdida')
  await expect(page.getByText(`${datos.total} rondas.`, { exact: true })).toBeVisible()
  const pedidos = []
  page.on('request', (request) => {
    if (request.url().includes('/api/rounds/')) pedidos.push(new URL(request.url()).searchParams)
  })
  const { filas } = await bajar(page)
  expect(filas.map((f) => ({ Cuándo: f.Cuándo, Ronda: f.Ronda }))).toEqual(datos.rounds.map(comoEnElArchivo))
  // en seed_demo toda ronda en defensa se perdio: el lado se ve en lo que se pide, no en las filas
  expect(pedidos.map(Object.fromEntries)).toEqual([{ ...busqueda, limit: '200', offset: '0' }])

  expect(errores).toEqual([])
})

test('con una sola pagina baja lo que se ve, sin volver a pedir la lista', async ({ page }) => {
  const errores = vigilarConsola(page)
  const datos = await rondas(page, { kind: 'apertura-perdida' })
  expect(datos.total).toBeLessThanOrEqual(50)
  await page.goto('/rondas/apertura-perdida')
  await expect(page.locator('tbody tr')).toHaveCount(datos.total)

  const pedidos = []
  page.on('request', (request) => {
    if (request.url().includes('/api/rounds/')) pedidos.push(request.url())
  })
  const { filas } = await bajar(page)
  expect(filas).toHaveLength(datos.total)
  expect(pedidos).toEqual([])

  expect(errores).toEqual([])
})

// seed_demo tiene 29 partidas, una sola pagina: se reparten 120 copias de una de verdad
const TOTAL = 120

async function conMuchasPartidas(page, alPedir = () => null) {
  const [modelo] = (await (await page.request.get('/api/matches/')).json()).matches
  const todas = Array.from({ length: TOTAL }, (_, i) => ({
    ...modelo,
    id: 1000 + TOTAL - i,
    map: `Mapa ${i}`,
    // 7 es coprimo con 120: cada partida tiene un numero de bajas distinto y desordenado
    my_kills: (i * 7) % TOTAL,
  }))
  await page.route('**/api/matches/?*', async (route) => {
    const url = new URL(route.request().url())
    const limit = Number(url.searchParams.get('limit'))
    const offset = Number(url.searchParams.get('offset'))
    const otra = await alPedir({ limit, offset })
    if (otra) return route.fulfill(otra)
    return route.fulfill({ json: { total: TOTAL, limit, offset, matches: todas.slice(offset, offset + limit) } })
  })
}

test('el CSV de Partidas sale entero y con el orden de la tabla', async ({ page }) => {
  const errores = vigilarConsola(page)
  await conMuchasPartidas(page)
  await page.goto('/partidas')
  await page.getByRole('button', { name: 'Bajas', exact: true }).click()
  await expect(page.locator('th', { hasText: 'Bajas' })).toHaveAttribute('aria-sort', 'descending')

  const { filas } = await bajar(page)
  // ordenado entero, no pagina por pagina: 119, 118, ... 0
  expect(filas.map((f) => Number(f.Bajas))).toEqual(Array.from({ length: TOTAL }, (_, i) => TOTAL - 1 - i))
  expect(new Set(filas.map((f) => f.Mapa)).size).toBe(TOTAL)

  expect(errores).toEqual([])
})

// sin vigilarConsola: Chromium anota el 500 que la prueba provoca
test('si la descarga falla lo dice, no baja nada y se puede reintentar', async ({ page }) => {
  let soltar
  const espera = new Promise((listo) => {
    soltar = listo
  })
  let falla = true
  let deTodo = 0
  await conMuchasPartidas(page, async ({ limit }) => {
    if (limit === 50 || !falla) return null
    deTodo += 1
    await espera
    return { status: 500, json: { error: 'roto' } }
  })
  await page.goto('/partidas')
  const descargas = []
  page.on('download', (d) => descargas.push(d))

  await boton(page).focus()
  await page.keyboard.press('Enter')
  await expect(boton(page)).toHaveText('Descargando…')
  await expect(boton(page)).toHaveAttribute('aria-disabled', 'true')
  // apretar otra vez mientras baja no pide todo de nuevo
  await page.keyboard.press('Enter')
  soltar()

  const aviso = page.locator('.table-tools').getByRole('status')
  await expect(aviso).toHaveText(/^No se pudo descargar: 500 /)
  await expect(boton(page)).toHaveText('Descargar CSV')
  await expect(boton(page)).toHaveAttribute('aria-disabled', 'false')
  await expect(boton(page)).toBeFocused()
  expect(deTodo).toBe(1)
  expect(descargas).toHaveLength(0)

  falla = false
  const { filas } = await bajar(page)
  expect(filas).toHaveLength(TOTAL)
  await expect(aviso).toHaveText('')
})
