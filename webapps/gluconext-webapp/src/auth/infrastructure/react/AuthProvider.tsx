import {createContext, useContext, useEffect, useState, useMemo, type ReactNode} from 'react';
import type { AuthPort } from '@/auth/domain/port/AuthPort';
import { LoginUseCase } from '@/auth/application/usecase/loginUseCase';
import { LogoutUseCase } from '@/auth/application/usecase/logoutUseCase';
import { GetTokenUseCase } from '@/auth/application/usecase/getTokenUseCase';

interface AuthContextValue {
    isAuthenticated: boolean;
    isLoading: boolean;
    token: string | undefined;
    login: () => Promise<void>;
    logout: () => Promise<void>;
    getToken: () => string | undefined;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

interface AuthProviderProps {
    authPort: AuthPort;
    onInit: () => Promise<boolean>;
    children: ReactNode;
}

function AuthProvider({ authPort, onInit, children }: AuthProviderProps) {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [isLoading, setIsLoading] = useState(true);

    const useCases = useMemo(
        () => ({
            login: new LoginUseCase(authPort),
            logout: new LogoutUseCase(authPort),
            getToken: new GetTokenUseCase(authPort),
        }),
        [authPort],
    );

    useEffect(() => {
        onInit()
            .then((authenticated) => setIsAuthenticated(authenticated))
            .catch(() => setIsAuthenticated(false))
            .finally(() => setIsLoading(false));
    }, [onInit]);

    const login = async () => {
        await useCases.login.execute();
    };

    const logout = async () => {
        await useCases.logout.execute();
        setIsAuthenticated(false);
    };

    const getToken = () => {
        return useCases.getToken.execute();
    }

    const value: AuthContextValue = {
        isAuthenticated,
        isLoading,
        token: useCases.getToken.execute(),
        login,
        logout,
        getToken
    };

    return (
        <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
    );
}

function useAuth(): AuthContextValue {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}

export { AuthProvider, useAuth };
