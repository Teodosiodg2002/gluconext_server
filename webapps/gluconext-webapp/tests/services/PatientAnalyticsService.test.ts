import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { getAnalytics } from '@/services/PatientAnalyticsService'
import { API_BASE, PATIENT_ID, ROW_ID, STUDY_ID } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'

describe('getAnalytics', () => {
  it('devuelve analíticas parseadas', async () => {
    const result = await getAnalytics(
      'token',
      PATIENT_ID,
      STUDY_ID,
      '2025-01-01T00:00:00.000Z',
      '2025-01-02T00:00:00.000Z',
      ['glucose_mean']
    )

    expect(result).toHaveLength(1)
    expect(result[0]).toMatchObject({
      id: ROW_ID,
      analytics_type: 'glucose_mean',
    })
  })

  it('lanza si analytics no es válido', async () => {
    server.use(
      http.post(`${API_BASE}/analytics-queries`, () =>
        HttpResponse.json({ analytics: [{ bad: true }] })
      )
    )

    await expect(
      getAnalytics('token', PATIENT_ID, STUDY_ID, 'a', 'b', ['glucose_mean'])
    ).rejects.toThrow('Failed to fetch patient analytics')
  })
})
