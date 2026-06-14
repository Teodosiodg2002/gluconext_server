export const LOAD_PATIENT_ID = __ENV.LOAD_PATIENT_ID || 'load-patient-1';
export const LOAD_STUDY_ID = __ENV.LOAD_STUDY_ID || 'load-study-1';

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
