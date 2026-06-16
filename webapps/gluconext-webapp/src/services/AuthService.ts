import { type User } from '@/types/User';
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
      // PKCE (S256) requiere Web Crypto → solo en contexto seguro (HTTPS o localhost).
      // En http://192.168.x.x hay que desactivarlo; lo recomendable en local es usar localhost.
      pkceMethod: globalThis.isSecureContext ? 'S256' : false,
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
  const appBaseUrl = new URL(import.meta.env.BASE_URL, window.location.origin).toString();
  await keycloak.logout({ redirectUri: appBaseUrl });
}

export function getToken(): string | undefined {
  return keycloak?.token;
}

export function getUser(): User | undefined {
  const profile = keycloak?.profile;
  const token = keycloak?.tokenParsed as
    | { sub?: string; given_name?: string; family_name?: string; name?: string; email?: string; preferred_username?: string }
    | undefined;

  const name =
    profile?.firstName ??
    token?.given_name ??
    token?.name ??
    token?.preferred_username ??
    '';

  const surname = profile?.lastName ?? token?.family_name ?? '';

  return {
    id: profile?.id ?? token?.sub ?? '',
    name,
    surname,
    email: profile?.email ?? token?.email ?? '',
  };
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
