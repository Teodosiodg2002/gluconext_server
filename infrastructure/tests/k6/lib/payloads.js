// Deben coincidir con amqp/load_test_ids.py (patient-0 y study por defecto).
export const LOAD_PATIENT_ID =
  __ENV.LOAD_PATIENT_ID || '7fb62d05-0467-5972-801b-3816bc798cd0';
export const LOAD_STUDY_ID =
  __ENV.LOAD_STUDY_ID || '22222222-2222-4222-8222-222222222222';

const QUERY_WINDOW_MINUTES = 5;

function formatDateTime(date) {
  return date.toISOString().slice(0, 19);
}

function recentDateRange() {
  const end = new Date();
  const start = new Date(end.getTime() - QUERY_WINDOW_MINUTES * 60 * 1000);
  return {
    startDate: formatDateTime(start),
    endDate: formatDateTime(end),
  };
}

export const dataQueryBody = () =>
  JSON.stringify({
    patientId: LOAD_PATIENT_ID,
    studyId: LOAD_STUDY_ID,
    ...recentDateRange(),
    dataTypes: ['glucose', 'step'],
  });

export const analyticsQueryBody = () =>
  JSON.stringify({
    patientId: LOAD_PATIENT_ID,
    studyId: LOAD_STUDY_ID,
    ...recentDateRange(),
    analyticsTypes: ['glucose_trend', 'glucose_weight_linear'],
  });

export const jsonHeaders = { 'Content-Type': 'application/json' };
