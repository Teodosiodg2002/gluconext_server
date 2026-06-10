import i18n from 'i18next';
import backend from 'i18next-http-backend';
import { initReactI18next } from 'react-i18next';

const baseName = import.meta.env.VITE_BASE_NAME || '/';
const localeBase = baseName.endsWith('/') ? baseName : `${baseName}/`;

i18n
  .use(backend)
  .use(initReactI18next)
  .init({
    supportedLngs: ['en', 'da'],
    lng: 'en',
    fallbackLng: 'en',
    ns: ['common', 'error', 'deployment', 'participant', 'doctor_assignments'],
    backend: {
      loadPath: `${localeBase}locales/{{lng}}/{{ns}}.json`,
    },
  });

export default i18n;
