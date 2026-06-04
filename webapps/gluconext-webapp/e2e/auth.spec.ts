import { test, expect } from '@playwright/test'
import { setupApiMocks } from './helpers'

test.describe('Autenticación (modo E2E)', () => {
  test.beforeEach(async ({ page }) => {
    await setupApiMocks(page)
  })

  test('redirige desde /login al dashboard si la sesión E2E está activa', async ({
    page,
  }) => {
    await page.goto('/login')

    await expect(page.getByText('Paciente y estudio')).toBeVisible()
    await expect(page).toHaveURL(/\/$/)
  })

  test('muestra el usuario E2E en el menú de navegación', async ({ page }) => {
    await page.goto('/')

    await page.getByRole('button').first().click()

    await expect(page.getByText(/Hola:\s*Luis/i)).toBeVisible()
    await expect(page.getByText('luis.e2e@gluconext.test')).toBeVisible()
  })
})
