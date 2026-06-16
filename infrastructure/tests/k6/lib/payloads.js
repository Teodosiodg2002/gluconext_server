// Deben coincidir con amqp/load_test_ids.py (patient-0 y study por defecto).
export const LOAD_PATIENT_ID =
  __ENV.LOAD_PATIENT_ID || '7fb62d05-0467-5972-801b-3816bc798cd0';
export const LOAD_STUDY_ID =
  __ENV.LOAD_STUDY_ID || '22222222-2222-4222-8222-222222222222';

export const dataQueryBody = () =>
  JSON.stringify({
    patientId: LOAD_PATIENT_ID,
    studyId: LOAD_STUDY_ID,
    startDate: '2025-01-01T00:00:00',
    endDate: '2026-12-31T23:59:59',
    dataTypes: ['glucose', 'step', 'glucose_rounded'],
  });

export const analyticsQueryBody = () =>
  JSON.stringify({
    patientId: LOAD_PATIENT_ID,
    studyId: LOAD_STUDY_ID,
    startDate: '2025-01-01T00:00:00',
    endDate: '2026-12-31T23:59:59',
    analyticsTypes: ['glucose_mean', 'glucose_trend', 'glucose_weight_linear'],
  });

export const jsonHeaders = { 'Content-Type': 'application/json' };
