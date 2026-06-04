/**
 * Sustituto de @/services/AuthService solo cuando Vite arranca con vite.config.e2e.ts
 * (npm run dev:e2e). No se usa en builds de producción ni en npm run dev normal.
 */
import type { User } from '@/types/User'

export type AuthConfig = {
  url: string
  realm: string
  clientId: string
}

const E2E_USER: User = {
  id: 'e2e-doctor-1',
  name: 'Luis',
  surname: 'E2E',
  email: 'luis.e2e@gluconext.test',
}

export async function initAuth(config: AuthConfig): Promise<boolean> {
  void config
  return true
}

export async function login(): Promise<void> {}

export async function logout(): Promise<void> {}

export function getToken(): string | undefined {
  return 'e2e-test-token'
}

export function getUser(): User | undefined {
  return E2E_USER
}
