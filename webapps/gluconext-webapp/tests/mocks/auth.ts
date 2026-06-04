import type { ReactNode } from 'react'
import { vi } from 'vitest'
import type { User } from '@/types/User'

export const defaultUser: User = {
  id: 'doc-1',
  name: 'Luis',
  surname: 'Pérez',
  email: 'luis@hospital.example',
}

export const mockUseAuth = vi.fn()

vi.mock('@/provider/useAuth', () => ({
  useAuth: () => mockUseAuth(),
}))

vi.mock('@/provider/AuthProvider', () => ({
  AuthProvider: ({ children }: { children: ReactNode }) => children,
}))

type AuthMockState = {
  isAuthenticated?: boolean
  isLoading?: boolean
  user?: User | undefined
  logout?: () => Promise<void>
}

export function mockAuthState({
  isAuthenticated = true,
  isLoading = false,
  user = defaultUser,
  logout = vi.fn().mockResolvedValue(undefined),
}: AuthMockState = {}) {
  mockUseAuth.mockReturnValue({
    isAuthenticated,
    isLoading,
    login: vi.fn().mockResolvedValue(undefined),
    logout,
    getToken: () => 'test-token',
    getUser: () => user,
  })
}
