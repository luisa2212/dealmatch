// docs/tdd/06 — T-E2E-001…008, 012, 013. Escritorio y móvil.
import { test, expect, esMovil, sinScrollHorizontal, django } from './ayuda.js'

const P1 = 'Teléfono X 128 GB Negro'

async function buscar(page, texto) {
  await page.goto('/')
  const caja = page.getByRole('searchbox', { name: /Busca un producto/ })
  await caja.fill(texto)
  await caja.press('Enter')
}

test('T-E2E-001 buscar un producto y abrir su detalle', async ({ page }) => {
  await buscar(page, 'teléfono')
  await expect(page).toHaveURL(/\/buscar\?q=tel/)
  const tarjeta = page.getByTestId('tarjeta').filter({ hasText: P1 })
  await expect(tarjeta).toBeVisible()
  await expect(tarjeta).toContainText('$779.00')
  await expect(tarjeta.getByRole('img', { name: /Mejor precio/ })).toBeVisible()
  await tarjeta.getByRole('link').first().click()
  await expect(page.getByRole('heading', { level: 1, name: P1 })).toBeVisible()
})

test('T-E2E-002 búsqueda sin resultados', async ({ page }) => {
  await buscar(page, 'zzzzinexistente')
  await expect(page.getByText(/No encontramos/i).first()).toBeVisible()
  await expect(page.getByRole('link', { name: /categor/i }).first()).toBeVisible()
  await expect(page.getByTestId('tarjeta')).toHaveCount(0)
})

test('T-E2E-003 explorar por categoría', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('link', { name: 'Electrodomésticos' }).click()
  await expect(page.getByTestId('tarjeta').filter({ hasText: 'Licuadora Y 600 W' })).toBeVisible()
  await expect(page.getByTestId('tarjeta').filter({ hasText: P1 })).toHaveCount(0)
  await page.getByTestId('tarjeta').filter({ hasText: 'Licuadora Y 600 W' }).getByRole('link').first().click()
  await expect(page.getByTestId('oferta')).toHaveCount(2)
  await expect(page.getByRole('link', { name: 'Categoría inactiva' })).toHaveCount(0)
})

test('T-E2E-004 comparar un producto', async ({ page }, info) => {
  await buscar(page, 'teléfono')
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByRole('link').first().click()
  await expect(page.getByText('Teléfono de prueba para las pruebas E2E.')).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Especificaciones' })).toBeVisible()
  const ofertas = page.getByTestId('oferta')
  await expect(ofertas).toHaveCount(2) // A y B; ni C (pendiente) ni D (inactiva)
  await expect(page.locator('.detalle-ofertas')).not.toContainText('Tienda C')
  await expect(page.locator('.detalle-ofertas')).not.toContainText('Tienda D')
  const b = ofertas.filter({ hasText: 'Tienda B' })
  const a = ofertas.filter({ hasText: 'Tienda A' })
  await expect(b).toContainText('Mejor precio')
  await expect(b).toContainText('$779.00')
  await expect(b).toContainText('Disponibilidad no confirmada')
  await expect(b).not.toContainText('Agotado')
  await expect(b).toContainText(/Consultado/)
  await expect(a).toBeVisible()
  await expect(a).not.toContainText('Mejor precio')
  await expect(a).toContainText('Disponible según la tienda')
  // Escritorio: comparativa al lado; móvil: debajo.
  const info1 = await page.locator('.detalle-info').boundingBox()
  const ofs = await page.locator('.detalle-ofertas').boundingBox()
  if (esMovil(info)) expect(ofs.y).toBeGreaterThanOrEqual(info1.y + info1.height - 1)
  else expect(ofs.x).toBeGreaterThan(info1.x + info1.width - 1)
})

test('T-E2E-005 visitar tienda externa en pestaña nueva', async ({ page, context }) => {
  await buscar(page, 'teléfono')
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByRole('link').first().click()
  const enlace = page.getByTestId('oferta').filter({ hasText: 'Tienda B' }).getByRole('link', { name: /Ir a Tienda B/ })
  await expect(enlace).toHaveAttribute('target', '_blank')
  await expect(enlace).toHaveAttribute('rel', /noopener/)
  // La interceptación se pone en el CONTEXTO antes del clic: la pestaña nueva tampoco sale a la red.
  const pedidas = []
  await context.route(/^https:\/\/tiendab\.example\//, (r) => { pedidas.push(r.request().url()); return r.fulfill({ status: 200, body: 'externo-interceptado' }) })
  const [nueva] = await Promise.all([context.waitForEvent('page'), enlace.click()])
  await nueva.waitForLoadState()
  expect(nueva.url()).toMatch(/^https:\/\/tiendab\.example\/p\//)
  expect(pedidas.length).toBeGreaterThan(0)
})

test('T-E2E-006 consultar historial sin rellenar huecos', async ({ page }) => {
  await buscar(page, 'teléfono')
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByRole('link').first().click()
  await expect(page.getByTestId('grafico-historial')).toBeVisible()
  await page.getByText(/Ver registros/).click()
  const filas = page.getByTestId('tabla-historial').locator('tbody tr')
  // A: 2 registros separados 20 días (hueco sin rellenar), B: 1, D: 1 (tienda hoy inactiva: su historia
  // real se conserva, T-API-009). C (coincidencia pendiente) nunca aparece. Ningún punto inventado.
  await expect(filas).toHaveCount(4)
  const textos = await filas.allInnerTexts()
  expect(textos.join('\n')).toMatch(/Tienda A[\s\S]*\$829\.00/)
  expect(textos.some((t) => t.includes('Tienda B') && t.includes('$779.00'))).toBe(true)
  expect(textos.some((t) => t.includes('Tienda C'))).toBe(false)
})

test('T-E2E-007 gestionar favoritos (locales, sin cuenta)', async ({ page, browser }) => {
  await buscar(page, 'teléfono')
  const tarjeta = page.getByTestId('tarjeta').filter({ hasText: P1 })
  const fav = tarjeta.getByTestId('favorito')
  await expect(fav).toHaveAttribute('aria-pressed', 'false')
  await fav.click()
  await expect(fav).toHaveAttribute('aria-pressed', 'true')
  await page.reload()
  await page.goto('/favoritos')
  await expect(page.getByTestId('tarjeta').filter({ hasText: P1 })).toBeVisible()
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByRole('link').first().click()
  await page.getByTestId('favorito').click()
  await page.goto('/favoritos')
  await expect(page.getByTestId('tarjeta')).toHaveCount(0)
  await expect(page.getByText(/Aún no tienes favoritos/)).toBeVisible()
  // Otro "dispositivo": contexto nuevo sin datos del navegador.
  await fav.page().goto('/')
  const otro = await browser.newContext()
  const p2 = await otro.newPage()
  await p2.goto(page.url().replace(/\/$/, '') + '/favoritos')
  await expect(p2.getByText(/Aún no tienes favoritos/)).toBeVisible()
  await otro.close()
})

test('T-E2E-008 favorito de un producto desactivado', async ({ page }) => {
  await buscar(page, 'teléfono')
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByTestId('favorito').click()
  django("from apps.catalog.models import Product; Product.objects.filter(name='Teléfono X 128 GB Negro').update(is_active=False)")
  await page.goto('/favoritos')
  const item = page.getByTestId('favorito-no-disponible')
  await expect(item).toContainText('ya no está disponible')
  await item.getByRole('button', { name: 'Quitar de favoritos' }).click()
  await expect(page.getByText(/Aún no tienes favoritos/)).toBeVisible()
})

test('T-E2E-012 error recuperable de la API y reintento', async ({ page }) => {
  let fallos = 0
  await page.route('**/api/products/?**', async (r) => {
    if (fallos++ === 0) return r.fulfill({ status: 503, body: '{"detail":"x"}', contentType: 'application/json' })
    return r.fallback()
  })
  await page.goto('/buscar?q=tel%C3%A9fono')
  const alerta = page.getByRole('alert')
  await expect(alerta).toContainText('No pudimos cargar la información')
  await expect(alerta).not.toContainText('503')
  await alerta.getByRole('button', { name: 'Reintentar' }).click()
  await expect(page.getByTestId('tarjeta').filter({ hasText: P1 })).toBeVisible()
})

test('T-E2E-013 recorrido responsive sin desplazamiento horizontal', async ({ page }) => {
  for (const ancho of [375, 768, 1440]) {
    await page.setViewportSize({ width: ancho, height: 900 })
    for (const ruta of ['/', '/buscar?q=tel%C3%A9fono', '/favoritos']) {
      await page.goto(ruta)
      await page.waitForLoadState('networkidle')
      await sinScrollHorizontal(page)
    }
    await page.goto('/buscar?q=tel%C3%A9fono')
    await page.getByTestId('tarjeta').first().getByRole('link').first().click()
    await page.waitForLoadState('networkidle')
    await sinScrollHorizontal(page)
    await page.getByRole('link', { name: 'Tecnología y electrónica' }).first().click()
    await page.waitForLoadState('networkidle')
    await sinScrollHorizontal(page)
  }
})
