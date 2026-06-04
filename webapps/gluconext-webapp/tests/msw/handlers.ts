import { http, HttpResponse } from 'msw'
import {
  PATIENT_ID,
  ROW_ID,
  STUDY_ID,
  baseDataFields,
} from '@tests/fixtures'

export { PATIENT_ID, ROW_ID, STUDY_ID, baseDataFields }

export const API_BASE = 'http://test-api.local'

export const doctorPatientsFixture = [
  {
    id: 'ps-1',
    patient: {
      id: PATIENT_ID,
      name: 'Ana',
      lastName: 'García',
      userName: 'ana.garcia',
      email: 'ana@example.com',
    },
    study: { id: STUDY_ID, name: 'Estudio A' },
  },
]

export const handlers = [
  http.get(`${API_BASE}/my-patients`, () => {
    return HttpResponse.json(doctorPatientsFixture)
  }),

  http.post(`${API_BASE}/data-queries`, async () => {
    return HttpResponse.json({
      data: [
        {
          ...baseDataFields,
          data_type: 'glucose',
          glucose_value: 110,
        },
      ],
    })
  }),

  http.post(`${API_BASE}/analytics-queries`, async () => {
    return HttpResponse.json({
      analytics: [
        {
          id: ROW_ID,
          study_id: STUDY_ID,
          patient_id: PATIENT_ID,
          predicted_value: 100,
          predicted_at: 1_700_000_000_000,
          analytics_type: 'glucose_mean',
        },
      ],
    })
  }),

  http.post(`${API_BASE}/recommendations-queries`, async () => {
    return HttpResponse.json({
      recommendations: [
        {
          id: ROW_ID,
          study_id: STUDY_ID,
          patient_id: PATIENT_ID,
          predicted_value: 95,
          recommendation_text: 'Descansar',
          created_at: 1_700_000_000_000,
        },
      ],
    })
  }),
]
