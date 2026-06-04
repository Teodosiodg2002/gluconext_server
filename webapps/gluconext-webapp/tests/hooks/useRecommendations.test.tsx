import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { waitFor } from '@testing-library/react'
import useRecommendations from '@/hooks/useRecommendations'
import { PATIENT_ID, ROW_ID, STUDY_ID } from '@tests/fixtures'
import { API_BASE } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderHookWithQuery } from '@tests/renderHook'

describe('useRecommendations', () => {
  it('no hace fetch sin paciente ni estudio', () => {
    const { result } = renderHookWithQuery(() =>
      useRecommendations(PATIENT_ID, '', 'a', 'b')
    )

    expect(result.current.fetchStatus).toBe('idle')
    expect(result.current.data).toBeUndefined()
  })

  it('devuelve recomendaciones parseadas', async () => {
    const { result } = renderHookWithQuery(() =>
      useRecommendations(
        PATIENT_ID,
        STUDY_ID,
        '2025-01-01T00:00:00.000Z',
        '2025-01-02T00:00:00.000Z'
      )
    )

    await waitFor(() => expect(result.current.isSuccess).toBe(true))

    expect(result.current.data?.[0]).toMatchObject({
      id: ROW_ID,
      recommendation_text: 'Descansar',
    })
  })

  it('expone error cuando el servicio falla', async () => {
    server.use(
      http.post(`${API_BASE}/recommendations-queries`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    const { result } = renderHookWithQuery(() =>
      useRecommendations(PATIENT_ID, STUDY_ID, 'a', 'b')
    )

    await waitFor(() => expect(result.current.isError).toBe(true))
    expect(result.current.error?.message).toBe(
      'Failed to fetch recommendations data'
    )
  })
})
