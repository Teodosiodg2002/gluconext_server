import { useState, useEffect } from "react";
import { useAuth } from "../auth/infrastructure/react/AuthProvider";
import { useNavigate } from "react-router-dom";

export const LoginPage = () => {
  const { isAuthenticated, isLoading, login, logout, getToken } = useAuth();
  const navigate = useNavigate();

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

  useEffect(() => {
    if (!isLoading) {
      if (isAuthenticated) {
        navigate("/", { replace: true }); // Cambia la ruta según tu app
      }
    }
  }, [isAuthenticated, isLoading, navigate]);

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
        <img src="/gluconext-logo2.png" alt="GlucoNext Logo" className="h-64 w-64" />
        <div className="w-full max-w-xs"> 
          <button
            onClick={login}
            className="rounded-lg bg-teal-700 px-6 py-2 w-full text-white hover:bg-teal-800 cursor-pointer"
          >
            Iniciar sesión
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen flex-col items-center justify-center gap-4">
      <img src="/gluconext-logo2.png" alt="GlucoNext Logo" className="h-64 w-64"/>
      <div className="w-full max-w-xs space-y-2"> 
        <button
          onClick={logout}
          className="rounded-lg w-full bg-red-600 px-6 py-2 text-white hover:bg-red-700"
        >
          Cerrar sesión
        </button>
        <button
          onClick={testApigateway}
          className="rounded-lg w-full bg-gray-600 px-6 py-2 text-white hover:bg-gray-700">
          Probar API Gateway
        </button>
      </div>
      {apiResponse && (
        <div className="mt-4 rounded-lg bg-gray-100 p-4">
          <p className="text-gray-800">{apiResponse}</p>
        </div>
      )}
    </div>
  );
}