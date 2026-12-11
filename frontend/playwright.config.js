// E2E (docs/tdd/06). Levanta backend con config.settings.e2e (datos canónicos ficticios) y Vite.
// Cada flujo corre en escritorio y móvil. Sin red externa: lo que no sea localhost se bloquea.
import { defineConfig, devices } from '@playwright/test'

const API = Number(process.env.E2E_API_PORT || 8010)
const WEB = Number(process.env.E2E_WEB_PORT || 5183)

export default defineConfig({
  testDir: 'tests/e2e',
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [['list']],
  use: { baseURL: `http://127.0.0.1:${WEB}`, locale: 'es-PA', timezoneId: 'America/Panama', trace: 'off' },
  projects: [
    { name: 'escritorio', use: { viewport: { width: 1440, height: 900 } } },
    { name: 'movil', use: { ...devices['Pixel 5'], viewport: { width: 375, height: 812 } } },
  ],
  webServer: [
    {
      command: `sh ../scripts/e2e-backend.sh ${API}`,
      url: `http://127.0.0.1:${API}/api/health/`,
      reuseExistingServer: false,
      stdout: 'ignore',
      timeout: 120_000,
    },
    {
      command: `npx vite --host 127.0.0.1 --port ${WEB} --strictPort`,
      url: `http://127.0.0.1:${WEB}`,
      env: { VITE_API_PROXY: `http://127.0.0.1:${API}` },
      reuseExistingServer: false,
      stdout: 'ignore',
      timeout: 120_000,
    },
  ],
})
