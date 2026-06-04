import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { waitFor } from '@testing-library/react'
import usePatientData from '@/hooks/usePatientData'
import { PATIENT_ID, STUDY_ID } from '@tests/fixtures'
import { API_BASE } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderHookWithQuery } from '@tests/renderHook'

describe('usePatientData', () => {
  it('no hace fetch si faltan paciente o estudio', () => {
    const { result } = renderHookWithQuery(() =>
      usePatientData('', STUDY_ID, '2025-01-01', '2025-01-02', ['glucose'])
    )

    expect(result.current.fetchStatus).toBe('idle')
    expect(result.current.data).toBeUndefined()
  })

  it('devuelve datos de glucosa cuando la petición tiene éxito', async () => {
    const { result } = renderHookWithQuery(() =>
      usePatientData(
        PATIENT_ID,
        STUDY_ID,
        '2025-01-01T00:00:00.000Z',
        '2025-01-02T00:00:00.000Z',
        ['glucose']
      )
    )

    await waitFor(() => expect(result.current.isSuccess).toBe(true))

    expect(result.current.data).toHaveLength(1)
    expect(result.current.data?.[0]).toMatchObject({ data_type: 'glucose' })
  })

  it('expone error cuando el servicio falla', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json(null, { status: 503 })
      )
    )

    const { result } = renderHookWithQuery(() =>
      usePatientData(PATIENT_ID, STUDY_ID, 'a', 'b', ['glucose'])
    )

    await waitFor(() => expect(result.current.isError).toBe(true))
    expect(result.current.error?.message).toBe('Failed to fetch patient data')
  })
})
