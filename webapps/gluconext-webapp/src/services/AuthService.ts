import Keycloak from 'keycloak-js';

let keycloak: Keycloak | null = null;
let initPromise: Promise<boolean> | null = null;

export type AuthConfig = {
  url: string;
  realm: string;
  clientId: string;
};

export async function initAuth(config: AuthConfig): Promise<boolean> {
  if (initPromise) return initPromise;
  if (keycloak) return keycloak.authenticated ?? false;

  initPromise = (async () => {
    keycloak = new Keycloak(config);
    const authenticated = await keycloak.init({
      onLoad: 'check-sso',
      silentCheckSsoRedirectUri: window.location.origin + '/silent-check-sso.html',
      pkceMethod: 'S256',
    });
    if (authenticated) {
      setupTokenRefresh();
    }
    return authenticated;
  })();

  return initPromise;
}

export async function login(): Promise<void> {
  if (!keycloak) throw new Error('Auth not initialized');
  await keycloak.login();
}

export async function logout(): Promise<void> {
  if (!keycloak) throw new Error('Auth not initialized');
  await keycloak.logout({ redirectUri: window.location.origin });
}

export function getToken(): string | undefined {
  return keycloak?.token;
}

function setupTokenRefresh(): void {
  if (!keycloak) return;
  setInterval(async () => {
    try {
      await keycloak!.updateToken(30);
    } catch {
      if (keycloak!.authenticated) {
        await keycloak!.login();
      }
    }
  }, 60_000);
}
