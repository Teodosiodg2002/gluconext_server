/** UUIDs fijos para fixtures de tests. */
export const STUDY_ID = '11111111-1111-4111-8111-111111111111'
export const PATIENT_ID = '22222222-2222-4222-8222-222222222222'
export const ROW_ID = '33333333-3333-4333-8333-333333333333'

export const baseDataFields = {
  id: ROW_ID,
  study_id: STUDY_ID,
  patient_id: PATIENT_ID,
  unit: 'mg/dL',
  measured_at: 1_700_000_000_000,
}

/** TFM (US #7, tarea #12): las tres predicciones de un mismo paciente. El modelo predice a una hora. */
export const MEAN_ID = '44444444-4444-4444-8444-444444444444'
export const LINEAR_ID = '55555555-5555-4555-8555-555555555555'
export const MODEL_ID = '66666666-6666-4666-8666-666666666666'

const basePrediction = { study_id: STUDY_ID, patient_id: PATIENT_ID }

export const threePredictions = [
  {
    ...basePrediction,
    id: MEAN_ID,
    predicted_value: 147.875,
    predicted_at: 1_700_000_000_000,
    analytics_type: 'glucose_mean',
  },
  {
    ...basePrediction,
    id: LINEAR_ID,
    predicted_value: 198.84,
    predicted_at: 1_700_000_000_350,
    analytics_type: 'glucose_weight_linear',
  },
  {
    ...basePrediction,
    id: MODEL_ID,
    predicted_value: 189.158935546875,
    predicted_at: 1_700_001_800_000,
    analytics_type: 'glucose_model',
    model_name: 'modelo-2',
  },
]
