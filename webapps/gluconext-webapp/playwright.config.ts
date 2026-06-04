import { defineConfig, devices } from '@playwright/test'

/** Puerto distinto de `vite` (5173); usa vite.config.e2e.ts (stub de auth). */
const e2ePort = 5174
const baseURL = `http://127.0.0.1:${e2ePort}`

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: process.env.CI ? 'github' : 'list',
  timeout: 30_000,
  use: {
    baseURL,
    headless: !!process.env.CI,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'on-first-retry',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: {
    command: `npm run dev:e2e -- --host 127.0.0.1 --port ${e2ePort}`,
    url: baseURL,
    // No reutilizar otro vite en 5174 sin vite.config.e2e (provocaba "Cargando..." infinito)
    reuseExistingServer: false,
    timeout: 120_000,
    env: {
      VITE_BASE_URL: '/',
      VITE_API_URL: 'http://127.0.0.1:9090',
      VITE_KEYCLOAK_URL: 'http://127.0.0.1:8080',
      VITE_KEYCLOAK_REALM: 'e2e',
      VITE_KEYCLOAK_CLIENT_ID: 'gluconext-webapp-e2e',
    },
  },
})
