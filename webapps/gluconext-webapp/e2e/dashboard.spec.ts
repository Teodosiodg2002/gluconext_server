import { test, expect } from '@playwright/test'
import { E2E_PATIENT_ID, E2E_STUDY_ID } from './fixtures/api'
import { selectPatientAna, setupApiMocks } from './helpers'

test.describe('Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    await setupApiMocks(page)
  })

  test('carga el dashboard autenticado en modo E2E', async ({ page }) => {
    // Act
    await page.goto('/')

    // Assert
    await expect(page.getByText('Paciente y estudio')).toBeVisible()
    await expect(page.getByRole('heading', { name: 'Últimos datos' })).toBeVisible()
  })

  test('selecciona paciente y muestra últimos datos de glucosa', async ({ page }) => {
    // Act
    await page.goto('/')
    await selectPatientAna(page)

    // Assert
    await expect(page.getByText('110')).toBeVisible()
    await expect(page.getByText(/mg\/dL/i)).toBeVisible()
  })

  test('navega a la página de glucosa desde el dashboard', async ({ page }) => {
    // Act
    await page.goto('/')
    await selectPatientAna(page)
    await page.getByText('Resumen de Glucosa').click()

    // Assert
    await expect(page).toHaveURL(
      new RegExp(`/glucose-data/${E2E_STUDY_ID}/${E2E_PATIENT_ID}`)
    )
    await expect(
      page.getByRole('heading', { name: 'Datos de glucosa' })
    ).toBeVisible()
    await expect(page.getByText(/estudio: estudio a/i)).toBeVisible()
  })

  test('muestra aviso al navegar sin paciente seleccionado', async ({ page }) => {
    // Act
    await page.goto('/')
    await page.getByText('Resumen de Glucosa').click()

    // Assert
    await expect(
      page.getByRole('alert').filter({
        hasText: 'Selecciona un paciente y un estudio para ver los datos',
      })
    ).toBeVisible()
  })
})
