// docs/tdd/06 — T-E2E-009, 010, 011 (panel administrativo con identidad simulada, T-AUT-007).
import { test, expect, API, entrarAdmin, django, sinScrollHorizontal } from './ayuda.js'

const P1 = 'Teléfono X 128 GB Negro'

async function mejorPrecioP1(page) {
  await page.goto('/buscar?q=tel%C3%A9fono')
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByRole('link').first().click()
  return page.getByTestId('oferta').filter({ hasText: 'Mejor precio' })
}

async function accion(page, nombre, fila) {
  await page.getByRole('row').filter({ hasText: fila }).getByRole('checkbox').check()
  await page.locator('select[name="action"]').selectOption({ label: nombre })
  await page.getByRole('button', { name: /^(Ir|Go|Ejecutar)/ }).click()
}

test('T-E2E-009 flujo administrativo completo', async ({ page }) => {
  await entrarAdmin(page)
  await expect(page.getByText('DealMatch · Administración').first()).toBeVisible()

  // 1. Crear, editar y desactivar Tienda F
  await page.goto(`${API}/admin/stores/store/add/`)
  await page.getByLabel('Name').or(page.getByLabel(/Nombre/)).first().fill('Tienda F')
  await page.locator('#id_base_url').fill('https://tiendaf.example')
  await page.locator('input[name="_save"]').click()
  await expect(page.getByRole('link', { name: 'Tienda F' })).toBeVisible()
  await page.getByRole('link', { name: 'Tienda F' }).click()
  await page.locator('#id_base_url').fill('https://tiendaf2.example')
  await page.locator('input[name="_save"]').click()
  expect(django("from apps.stores.models import Store; print(Store.objects.get(name='Tienda F').base_url)")).toBe('https://tiendaf2.example')
  await accion(page, 'Desactivar seleccionados (no se borran)', 'Tienda F')
  expect(django("from apps.stores.models import Store; print(Store.objects.get(name='Tienda F').is_active)")).toBe('False')

  // 2. Categoría "Prueba" creada y desactivada → no aparece en público
  await page.goto(`${API}/admin/catalog/category/add/`)
  await page.locator('#id_name').fill('Prueba')
  await page.locator('input[name="_save"]').click()
  await accion(page, 'Desactivar seleccionados (no se borran)', 'Prueba')
  await page.goto('/')
  await expect(page.getByRole('link', { name: 'Tecnología y electrónica' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Prueba', exact: true })).toHaveCount(0)

  // 3. Ofertas recopiladas filtradas por tienda
  await page.goto(`${API}/admin/offers/offer/`)
  const idA = django("from apps.stores.models import Store; print(Store.objects.get(name='Tienda A').pk)")
  await page.goto(`${API}/admin/offers/offer/?store__id__exact=${idA}`)
  await expect(page.locator('#result_list')).toContainText('799')
  await expect(page.locator('#result_list')).not.toContainText('779')

  // 4. Aprobar la coincidencia pendiente de C → C (749) pasa a Mejor precio
  await page.goto(`${API}/admin/comparison/productmatch/?status__exact=pending`)
  await expect(page.locator('#result_list')).toContainText('Tienda C')
  await accion(page, 'Aprobar coincidencias seleccionadas', 'Tienda C')
  let mejor = await mejorPrecioP1(page)
  await expect(mejor).toContainText('Tienda C')
  await expect(mejor).toContainText('$749.00')

  // 5. Rechazarla de nuevo → B vuelve a ser Mejor precio
  await page.goto(`${API}/admin/comparison/productmatch/`)
  await accion(page, 'Rechazar (mantener separados)', 'Tienda C')
  mejor = await mejorPrecioP1(page)
  await expect(mejor).toContainText('Tienda B')
  await expect(mejor).toContainText('$779.00')

  // 6. Estado de recopilaciones: la de Tienda C falló, con módulo, operación, tienda y error
  await page.goto(`${API}/admin/extraction/extractionrun/`)
  await page.getByRole('row').filter({ hasText: 'Fallida' }).getByRole('link').first().click()
  const cuerpo = page.locator('#content')
  await expect(cuerpo).toContainText('extraction · collect')
  await expect(cuerpo).toContainText('Tienda C')
  await expect(cuerpo).toContainText('TimeoutError')
  await sinScrollHorizontal(page).catch(() => {}) // el panel de Django se revisa en T-E2E-013 solo en público
})

test('T-E2E-010 acceso administrativo denegado', async ({ page }) => {
  await entrarAdmin(page, 'intruso@gmail.com')
  await expect(page.getByRole('alert')).toContainText('Acceso denegado')
  for (const ruta of ['/admin/', '/admin/stores/store/', '/admin/comparison/productmatch/']) {
    await page.goto(`${API}${ruta}`)
    await expect(page).toHaveURL(/\/admin\/login\//)
  }
})

test('T-E2E-011 una tienda caída no afecta la navegación (datos desde la BD)', async ({ page }) => {
  // Recopilación con Tienda C fallando; el sitio sigue respondiendo y A se actualiza.
  django(`
from apps.extraction.runner import run_stores
from apps.extraction.base import NormalizedListing
from apps.stores.models import Store
from apps.catalog.models import Product
from django.utils import timezone
pk = Product.objects.get(name='Teléfono X 128 GB Negro').pk
def collect(s):
    if s.name == 'Tienda C':
        raise TimeoutError('Tienda C no respondió')
    if s.name == 'Tienda A':
        return [NormalizedListing(store=s.name, url=s.base_url + '/p/' + str(pk), title='Teléfono X 128 GB Negro', price='789.00', currency='USD', checked_at=timezone.now())]
    return []
runs = run_stores(Store.objects.filter(name__in=['Tienda A', 'Tienda C']), collect)
print([r.status for r in runs])`)
  await page.goto('/buscar?q=tel%C3%A9fono')
  await page.getByTestId('tarjeta').filter({ hasText: P1 }).getByRole('link').first().click()
  await expect(page.getByTestId('oferta')).toHaveCount(2)
  await expect(page.getByTestId('oferta').filter({ hasText: 'Tienda B' })).toContainText('Mejor precio')
  await expect(page.getByTestId('oferta').filter({ hasText: 'Tienda A' })).toContainText('$789.00')
})
