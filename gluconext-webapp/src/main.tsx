import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { AuthProvider } from './auth/infrastructure/react/AuthProvider';
import { KeycloakAdapter } from './auth/infrastructure/adapter/KeycloakAdapter';
import Router from './router';
import './index.css';

const keycloakAdapter = new KeycloakAdapter({
  url: import.meta.env.VITE_KEYCLOAK_URL,
  realm: import.meta.env.VITE_KEYCLOAK_REALM,
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID,
});

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <AuthProvider
      authPort={keycloakAdapter}
      onInit={() => keycloakAdapter.init()}
    >
      <Router />
    </AuthProvider>
  </StrictMode>,
)
