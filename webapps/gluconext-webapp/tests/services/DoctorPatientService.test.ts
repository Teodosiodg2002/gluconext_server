import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { getDoctorPatients } from '@/services/DoctorPatientService'
import api from '@/lib/axios'
import { API_BASE, doctorPatientsFixture } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'

describe('getDoctorPatients', () => {
  it('devuelve pacientes parseados y envía el token', async () => {
    let authorization: string | null = null
    server.use(
      http.get(`${API_BASE}/my-patients`, ({ request }) => {
        authorization = request.headers.get('Authorization')
        return HttpResponse.json(doctorPatientsFixture)
      })
    )

    const result = await getDoctorPatients('secret-token')

    expect(authorization).toBe('Bearer secret-token')
    expect(api.defaults.headers.common.Authorization).toBe('Bearer secret-token')
    expect(result).toHaveLength(1)
    expect(result[0].patient.name).toBe('Ana')
  })

  it('lanza si la respuesta no cumple el schema', async () => {
    server.use(
      http.get(`${API_BASE}/my-patients`, () => HttpResponse.json([{ id: 'x' }]))
    )

    await expect(getDoctorPatients('token')).rejects.toThrow(
      'Failed to fetch doctor patients'
    )
  })

  it('lanza si el servidor responde con error', async () => {
    server.use(
      http.get(`${API_BASE}/my-patients`, () =>
        HttpResponse.json({ error: 'fail' }, { status: 500 })
      )
    )

    await expect(getDoctorPatients('token')).rejects.toThrow(
      'Failed to fetch doctor patients'
    )
  })
})
