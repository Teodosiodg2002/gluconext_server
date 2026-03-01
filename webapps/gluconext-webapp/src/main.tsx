import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { KeycloakAdapter } from './auth/infrastructure/adapter/KeycloakAdapter';
import Router from './router';
import './index.css';
import 'bootstrap-icons/font/bootstrap-icons.css';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './auth/infrastructure/react/AuthProvider';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
const queryClient = new QueryClient()

const keycloakAdapter = new KeycloakAdapter({
  url: import.meta.env.VITE_KEYCLOAK_URL,
  realm: import.meta.env.VITE_KEYCLOAK_REALM,
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID,
});

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>  
      <AuthProvider
        authPort={keycloakAdapter}
        onInit={() => keycloakAdapter.init()}
        >
          <Router />
          <ReactQueryDevtools />
        </AuthProvider>
    </QueryClientProvider>
  </StrictMode>,
)
