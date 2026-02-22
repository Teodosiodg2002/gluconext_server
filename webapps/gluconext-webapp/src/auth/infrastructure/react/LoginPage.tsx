import { useState } from "react";
import { useAuth } from "./AuthProvider";

export const LoginPage = () => {
  const { isAuthenticated, isLoading, login, logout, getToken } = useAuth();

  const [apiResponse, setApiResponse] = useState<string | null>(null);

  const testApigateway = async () => {
    try {
      const response = await fetch('http://192.168.1.141:9090/api/data/search', {
        headers: {
          Authorization: `Bearer ${getToken()}`,
        },
      });
      const data = await response.json();
      alert(`API Gateway Response: ${data.message}`);
      setApiResponse(data.message);
    } catch (error) {
      alert(`Error connecting to API Gateway: ${error}`);
      
      setApiResponse('Error connecting to API Gateway');
    }
  }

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
      <h1 className="text-4xl font-bold text-white">GlucoNext</h1>
      <p className="text-white">✓ Sesión iniciada</p>
      <button
        onClick={logout}
        className="rounded-lg bg-red-600 px-6 py-2 text-white hover:bg-red-700"
      >
        Cerrar sesión
      </button>
      <button
        onClick={testApigateway}
        className="rounded-lg bg-gray-600 px-6 py-2 text-white hover:bg-gray-700">
        Probar API Gateway
      </button>
      {apiResponse && (
        <div className="mt-4 rounded-lg bg-gray-100 p-4">
          <p className="text-gray-800">{apiResponse}</p>
        </div>
      )}
    </div>
  );
}