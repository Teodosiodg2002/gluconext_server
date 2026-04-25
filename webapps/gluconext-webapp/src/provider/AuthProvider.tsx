import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import * as AuthService from '@/services/AuthService';
import type { User } from '@/types/User';

interface AuthContextValue {
  isAuthenticated: boolean;
  isLoading: boolean;
  login: () => Promise<void>;
  logout: () => Promise<void>;
  getToken: () => string | undefined;
  getUser: () => User | undefined;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

interface AuthProviderProps {
  config: AuthService.AuthConfig;
  children: ReactNode;
}

function AuthProvider({ config, children }: AuthProviderProps) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    AuthService.initAuth(config)
      .then(setIsAuthenticated)
      .catch(() => setIsAuthenticated(false))
      .finally(() => setIsLoading(false));
  }, [config.url, config.realm, config.clientId]);

  const login = async () => {
    await AuthService.login();
  };

  const logout = async () => {
    await AuthService.logout();
    setIsAuthenticated(false);
  };

  const getToken = () => AuthService.getToken();

  const getUser = () => AuthService.getUser();

  const value: AuthContextValue = {
    isAuthenticated,
    isLoading,
    login,
    logout,
    getToken,
    getUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

export { AuthProvider, useAuth };
