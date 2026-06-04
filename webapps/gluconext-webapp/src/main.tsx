import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import Router from './router';
import './index.css';
import 'bootstrap-icons/font/bootstrap-icons.css';

import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './provider/AuthProvider';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';

const queryClient = new QueryClient();

const authConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL,
  realm: import.meta.env.VITE_KEYCLOAK_REALM,
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID,
};

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>  
      <AuthProvider config={authConfig}>
          <Router />
          {import.meta.env.VITE_HIDE_QUERY_DEVTOOLS !== 'true' && (
            <ReactQueryDevtools />
          )}
        </AuthProvider>
    </QueryClientProvider>
  </StrictMode>,
)
