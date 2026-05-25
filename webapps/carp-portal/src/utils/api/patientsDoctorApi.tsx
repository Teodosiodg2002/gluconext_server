import { getUser } from '@carp-dk/authentication-react';
import axios from 'axios';

const patientsDoctorBaseUrl =
  import.meta.env.VITE_PATIENTS_DOCTOR_BASE_URL ||
  import.meta.env.VITE_BASE_URL ||
  '/proxy';

const patientsDoctorApi = axios.create({
  baseURL: patientsDoctorBaseUrl,
});

patientsDoctorApi.interceptors.request.use((config) => {
  const token = getUser()?.access_token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default patientsDoctorApi;
