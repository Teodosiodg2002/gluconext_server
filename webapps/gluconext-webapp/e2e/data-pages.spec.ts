import { test, expect } from '@playwright/test'
import { E2E_PATIENT_ID, E2E_STUDY_ID } from './fixtures/api'
import { setupApiMocks } from './helpers'

const glucoseUrl = `/glucose-data/${E2E_STUDY_ID}/${E2E_PATIENT_ID}`
const stepUrl = `/step-data/${E2E_STUDY_ID}/${E2E_PATIENT_ID}`
const analyticsUrl = `/analytics/${E2E_STUDY_ID}/${E2E_PATIENT_ID}`
const recommendationsUrl = `/recommendations/${E2E_STUDY_ID}/${E2E_PATIENT_ID}`

test.describe('Páginas de datos', () => {
  test.beforeEach(async ({ page }) => {
    await setupApiMocks(page)
  })

  test('página de glucosa muestra filtros y mediciones', async ({ page }) => {
    // Act
    await page.goto(glucoseUrl)

    // Assert
    await expect(
      page.getByRole('region', { name: /filtros por rango de fechas — glucosa/i })
    ).toBeVisible()
    await expect(page.getByText('110 mg/dL')).toBeVisible()
    await expect(page.getByLabel(/tipo de glucosa/i)).toBeVisible()
  })

  test('página de pasos muestra recuento', async ({ page }) => {
    // Act
    await page.goto(stepUrl)

    // Assert
    await expect(
      page.getByRole('heading', { name: 'Datos de pasos' })
    ).toBeVisible()
    await expect(page.getByText('8500')).toBeVisible()
  })

  test('página de analíticas muestra predicción', async ({ page }) => {
    // Act
    await page.goto(analyticsUrl)

    // Assert
    await expect(page.getByRole('heading', { name: 'Analytics' })).toBeVisible()
    await expect(page.getByText('Media: 100 mg/dL')).toBeVisible()
  })

  test('página de recomendaciones muestra texto', async ({ page }) => {
    // Act
    await page.goto(recommendationsUrl)

    // Assert
    await expect(
      page.getByRole('heading', { name: 'Recomendaciones' })
    ).toBeVisible()
    await expect(page.getByText(/descansar/i)).toBeVisible()
  })

  test('botón volver regresa al dashboard', async ({ page }) => {
    // Act
    await page.goto(glucoseUrl)
    await page.getByRole('button', { name: /volver/i }).click()

    // Assert
    await expect(page).toHaveURL(/\/$/)
    await expect(page.getByText('Paciente y estudio')).toBeVisible()
  })
})
