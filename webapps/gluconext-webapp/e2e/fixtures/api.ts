/** Datos alineados con tests/msw/handlers y tests/fixtures. */
export const E2E_STUDY_ID = '11111111-1111-4111-8111-111111111111'
export const E2E_PATIENT_ID = '22222222-2222-4222-8222-222222222222'
export const E2E_ROW_ID = '33333333-3333-4333-8333-333333333333'

export const doctorPatients = [
  {
    id: 'ps-1',
    patient: {
      id: E2E_PATIENT_ID,
      name: 'Ana',
      lastName: 'García',
      userName: 'ana.garcia',
      email: 'ana@example.com',
    },
    study: { id: E2E_STUDY_ID, name: 'Estudio A' },
  },
]

export const glucoseDataResponse = {
  data: [
    {
      id: E2E_ROW_ID,
      study_id: E2E_STUDY_ID,
      patient_id: E2E_PATIENT_ID,
      unit: 'mg/dL',
      measured_at: 1_700_000_000_000,
      data_type: 'glucose',
      glucose_value: 110,
    },
  ],
}

export const stepDataResponse = {
  data: [
    {
      id: E2E_ROW_ID,
      study_id: E2E_STUDY_ID,
      patient_id: E2E_PATIENT_ID,
      unit: 'pasos',
      measured_at: 1_700_000_000_000,
      data_type: 'step',
      step_count: 8500,
    },
  ],
}

export const analyticsResponse = {
  analytics: [
    {
      id: E2E_ROW_ID,
      study_id: E2E_STUDY_ID,
      patient_id: E2E_PATIENT_ID,
      predicted_value: 100,
      predicted_at: 1_700_000_000_000,
      analytics_type: 'glucose_mean',
    },
  ],
}

export const recommendationsResponse = {
  recommendations: [
    {
      id: E2E_ROW_ID,
      study_id: E2E_STUDY_ID,
      patient_id: E2E_PATIENT_ID,
      predicted_value: 95,
      recommendation_text: 'Descansar',
      created_at: 1_700_000_000_000,
    },
  ],
}
