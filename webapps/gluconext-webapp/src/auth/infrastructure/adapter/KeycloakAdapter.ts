import Keycloak from 'keycloak-js';
import type { AuthPort } from '../../domain/port/AuthPort';

class KeycloakAdapter implements AuthPort {
    private readonly keycloak: Keycloak;

    constructor(config: { url: string; realm: string; clientId: string }) {
        this.keycloak = new Keycloak(config);
    }

    /** Infrastructure concern — not part of AuthPort */
    async init(): Promise<boolean> {
        const authenticated = await this.keycloak.init({
            onLoad: 'check-sso',
            silentCheckSsoRedirectUri:
                window.location.origin + '/silent-check-sso.html',
            pkceMethod: 'S256',
        });
        if (authenticated) {
            this.setupTokenRefresh();
        }
        return authenticated;
    }

    async login(): Promise<void> {
        await this.keycloak.login();
    }

    async logout(): Promise<void> {
        await this.keycloak.logout({ redirectUri: window.location.origin });
    }

    getToken(): string | undefined {
        console.log(`KeycloakAdapter: Returning token: ${this.keycloak.token}`); // Debug log
        return this.keycloak.token;
    }

    isAuthenticated(): boolean {
        return this.keycloak.authenticated ?? false;
    }

    private setupTokenRefresh(): void {
        setInterval(async () => {
            try {
                // updateToken(30) refresca si el token expira en <30s
                // Devuelve true si refrescó, false si aún es válido (no es un error)
                await this.keycloak.updateToken(30);
            } catch {
                // Solo redirigir a login cuando el refresh falla (ej: token expirado, red caída)
                if (this.keycloak.authenticated) {
                    await this.login();
                }
            }
        }, 60_000);
    }
}

export { KeycloakAdapter };