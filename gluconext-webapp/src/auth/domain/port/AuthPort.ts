interface AuthPort {
    login(): Promise<void>;
    logout(): Promise<void>;
    getToken(): string | undefined;
    isAuthenticated(): boolean;
}

export type { AuthPort };