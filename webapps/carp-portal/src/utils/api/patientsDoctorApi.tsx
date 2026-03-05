import axios from 'axios';

const patientsDoctorApi = axios.create({
  baseURL: import.meta.env.VITE_PATIENTS_DOCTOR_BASE_URL ?? 'http://localhost:6011',
});

export default patientsDoctorApi;
