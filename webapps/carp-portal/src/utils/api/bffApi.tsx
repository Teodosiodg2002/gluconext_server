import { getUser } from '@carp-dk/authentication-react';
import axios from 'axios';

const bffBaseUrl = import.meta.env.VITE_BFF_BASE_URL || '/bff';

const bffApi = axios.create({
  baseURL: bffBaseUrl,
});

bffApi.interceptors.request.use((config) => {
  const token = getUser()?.access_token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default bffApi;
