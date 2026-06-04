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
