import { http, HttpResponse } from 'msw'
import { describe, expect, it } from 'vitest'
import { getPatientData } from '@/services/PatientDataService'
import { API_BASE, PATIENT_ID, STUDY_ID, baseDataFields } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'

describe('getPatientData', () => {
  it('envía el body correcto y devuelve los puntos de datos', async () => {
    let body: Record<string, unknown> | undefined
    server.use(
      http.post(`${API_BASE}/data-queries`, async ({ request }) => {
        body = (await request.json()) as Record<string, unknown>
        return HttpResponse.json({
          data: [
            {
              ...baseDataFields,
              data_type: 'glucose',
              glucose_value: 99,
            },
          ],
        })
      })
    )

    const result = await getPatientData(
      'token',
      PATIENT_ID,
      STUDY_ID,
      '2025-01-01T00:00:00.000Z',
      '2025-01-02T00:00:00.000Z',
      ['glucose', 'step']
    )

    expect(body).toEqual({
      patientId: PATIENT_ID,
      studyId: STUDY_ID,
      startDate: '2025-01-01T00:00:00.000Z',
      endDate: '2025-01-02T00:00:00.000Z',
      dataTypes: ['glucose', 'step'],
    })
    expect(result).toHaveLength(1)
    expect(result[0]).toMatchObject({ data_type: 'glucose', glucose_value: 99 })
  })

  it('lanza si el JSON no cumple el schema', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json({ data: [{ invalid: true }] })
      )
    )

    await expect(
      getPatientData('token', PATIENT_ID, STUDY_ID, 'a', 'b', ['all'])
    ).rejects.toThrow('Failed to fetch patient data')
  })

  it('lanza ante error de red', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json(null, { status: 503 })
      )
    )

    await expect(
      getPatientData('token', PATIENT_ID, STUDY_ID, 'a', 'b', ['all'])
    ).rejects.toThrow('Failed to fetch patient data')
  })
})
