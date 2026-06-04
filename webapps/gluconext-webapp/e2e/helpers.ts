import type { Page } from '@playwright/test'
import {
  analyticsResponse,
  doctorPatients,
  glucoseDataResponse,
  recommendationsResponse,
  stepDataResponse,
} from './fixtures/api'

export async function setupApiMocks(page: Page) {
  await page.route('**/my-patients', (route) =>
    route.fulfill({ status: 200, json: doctorPatients })
  )

  await page.route('**/data-queries', async (route) => {
    const body = route.request().postDataJSON() as { dataTypes?: string[] }
    const types = body?.dataTypes ?? []
    const wantsStep = types.includes('step') && !types.includes('glucose')
    const json = wantsStep ? stepDataResponse : glucoseDataResponse
    await route.fulfill({ status: 200, json })
  })

  await page.route('**/analytics-queries', (route) =>
    route.fulfill({ status: 200, json: analyticsResponse })
  )

  await page.route('**/recommendations-queries', (route) =>
    route.fulfill({ status: 200, json: recommendationsResponse })
  )
}

export async function selectPatientAna(page: Page) {
  const search = page.getByLabel(/^paciente$/i)
  await search.fill('Ana')
  await page.getByRole('button', { name: /Ana García/i }).click()
}
