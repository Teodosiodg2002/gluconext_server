import axios from 'axios';

const patientsDoctorBaseUrl =
  import.meta.env.VITE_PATIENTS_DOCTOR_BASE_URL ||
  import.meta.env.VITE_BASE_URL ||
  '/proxy';

const patientsDoctorApi = axios.create({
  baseURL: patientsDoctorBaseUrl,
});

export default patientsDoctorApi;
