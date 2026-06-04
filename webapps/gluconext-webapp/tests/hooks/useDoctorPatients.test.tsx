import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { waitFor } from '@testing-library/react'
import useDoctorPatients from '@/hooks/useDoctorPatients'
import { PATIENT_ID } from '@tests/fixtures'
import { API_BASE, doctorPatientsFixture } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderHookWithQuery } from '@tests/renderHook'

describe('useDoctorPatients', () => {
  it('devuelve la lista de pacientes del doctor', async () => {
    const { result } = renderHookWithQuery(() => useDoctorPatients())

    await waitFor(() => expect(result.current.isSuccess).toBe(true))

    expect(result.current.data).toHaveLength(1)
    expect(result.current.data?.[0].patient.id).toBe(PATIENT_ID)
    expect(result.current.data?.[0].patient.name).toBe('Ana')
  })

  it('expone error cuando la petición falla', async () => {
    server.use(
      http.get(`${API_BASE}/my-patients`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    const { result } = renderHookWithQuery(() => useDoctorPatients())

    await waitFor(() => expect(result.current.isError).toBe(true))
    expect(result.current.error?.message).toBe('Failed to fetch doctor patients')
  })
})
