import { test as base, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const BACKEND = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../backend')
export const API = `http://127.0.0.1:${process.env.E2E_API_PORT || 8010}`

/** Vuelve a sembrar los datos canónicos antes de cada prueba (aislamiento). */
export function sembrar() {
  execFileSync(path.join(BACKEND, '.venv/bin/python'), ['manage.py', 'sembrar_e2e'], {
    cwd: BACKEND, env: { ...process.env, DJANGO_SETTINGS_MODULE: 'config.settings.e2e' }, stdio: 'ignore',
  })
}

/** Ejecuta código Django en la base E2E (p. ej. el admin desactiva un producto). */
export function django(codigo) {
  return execFileSync(path.join(BACKEND, '.venv/bin/python'), ['manage.py', 'shell', '-c', codigo], {
    cwd: BACKEND, env: { ...process.env, DJANGO_SETTINGS_MODULE: 'config.settings.e2e' },
  }).toString().trim()
}

export const test = base.extend({
  page: async ({ page }, use) => {
    sembrar()
    // Sin red externa: todo lo que no sea el servidor local se intercepta.
    await page.route(/^https?:\/\/(?!127\.0\.0\.1|localhost)/, (r) => r.fulfill({ status: 200, body: 'externo-interceptado' }))
    await use(page)
  },
})

export const esMovil = (testInfo) => testInfo.project.name === 'movil'

export async function sinScrollHorizontal(page) {
  const { ancho, vista } = await page.evaluate(() => ({
    ancho: document.documentElement.scrollWidth, vista: document.documentElement.clientWidth }))
  expect(ancho, 'hay desplazamiento horizontal').toBeLessThanOrEqual(vista)
}

export async function entrarAdmin(page, correo = 'admin@dealmatch.test') {
  await page.goto(`${API}/admin/login/`)
  await page.getByLabel(/Correo/).fill(correo)
  await page.getByRole('button', { name: 'Entrar' }).click()
}

export { expect }
