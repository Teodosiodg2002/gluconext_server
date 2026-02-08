import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import { AuthProvider, useAuth } from './auth/infrastructure/react/AuthProvider';
import { KeycloakAdapter } from './auth/infrastructure/adapter/KeycloakAdapter';

function App() {
  const { isAuthenticated, isLoading, login, logout } = useAuth();

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <p className="text-lg text-gray-500">Cargando...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="flex h-screen flex-col items-center justify-center gap-4">
        <h1 className="text-4xl font-bold">GlucoNext</h1>
        <button
          onClick={login}
          className="rounded-lg bg-blue-600 px-6 py-2 text-white hover:bg-blue-700"
        >
          Iniciar sesión
        </button>
      </div>
    );
  }

  return (
    <div className="flex h-screen flex-col items-center justify-center gap-4">
      <h1 className="text-4xl font-bold">GlucoNext</h1>
      <p className="text-green-600">✓ Sesión iniciada</p>
      <button
        onClick={logout}
        className="rounded-lg bg-red-600 px-6 py-2 text-white hover:bg-red-700"
      >
        Cerrar sesión
      </button>
    </div>
  );
}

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
      <App />
    </AuthProvider>
  </StrictMode>,
)
