import { renderHook, type RenderHookOptions } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import type { ReactNode } from 'react'
import { mockAuthState } from '@tests/mocks/auth'

type AuthMockParams = Parameters<typeof mockAuthState>[0]

export function createTestQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
      },
    },
  })
}

export function createQueryWrapper(queryClient: QueryClient) {
  return function QueryWrapper({ children }: { children: ReactNode }) {
    return (
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    )
  }
}

type RenderHookWithQueryOptions<TProps> = {
  auth?: AuthMockParams
  queryClient?: QueryClient
} & Omit<RenderHookOptions<TProps>, 'wrapper'>

export function renderHookWithQuery<TResult, TProps = void>(
  hook: (props: TProps) => TResult,
  options: RenderHookWithQueryOptions<TProps> = {}
) {
  const { auth, queryClient: providedClient, ...renderOptions } = options
  mockAuthState(auth)
  const queryClient = providedClient ?? createTestQueryClient()

  const result = renderHook(hook, {
    ...renderOptions,
    wrapper: createQueryWrapper(queryClient),
  })

  return { ...result, queryClient }
}
