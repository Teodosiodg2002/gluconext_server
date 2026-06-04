import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { getRecommendations } from '@/services/PatientRecommendationService'
import { API_BASE, PATIENT_ID, ROW_ID, STUDY_ID } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'

describe('getRecommendations', () => {
  it('devuelve recomendaciones parseadas', async () => {
    const result = await getRecommendations(
      'token',
      PATIENT_ID,
      STUDY_ID,
      '2025-01-01T00:00:00.000Z',
      '2025-01-02T00:00:00.000Z'
    )

    expect(result).toHaveLength(1)
    expect(result[0]).toMatchObject({
      id: ROW_ID,
      recommendation_text: 'Descansar',
    })
  })

  it('lanza si el JSON no cumple el schema', async () => {
    server.use(
      http.post(`${API_BASE}/recommendations-queries`, () =>
        HttpResponse.json({ recommendations: [{ id: 'x' }] })
      )
    )

    await expect(
      getRecommendations('token', PATIENT_ID, STUDY_ID, 'a', 'b')
    ).rejects.toThrow('Failed to parse recommendations data')
  })

  it('lanza ante error HTTP', async () => {
    server.use(
      http.post(`${API_BASE}/recommendations-queries`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    await expect(
      getRecommendations('token', PATIENT_ID, STUDY_ID, 'a', 'b')
    ).rejects.toThrow('Failed to fetch recommendations data')
  })
})
