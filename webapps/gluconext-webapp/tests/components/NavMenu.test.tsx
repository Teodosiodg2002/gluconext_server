import '@tests/mocks/auth'

import { describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import NavMenu from '@/components/NavMenu'
import { defaultUser, mockAuthState } from '@tests/mocks/auth'

describe('NavMenu', () => {
  it('muestra el nombre del usuario al abrir el menú', async () => {
    const user = userEvent.setup()
    mockAuthState()

    render(
      <MemoryRouter>
        <NavMenu
          name={defaultUser.name}
          surname={defaultUser.surname}
          email={defaultUser.email}
        />
      </MemoryRouter>
    )

    await user.click(screen.getByRole('button', { expanded: false }))

    expect(screen.getByText(/Hola:\s*Luis/i)).toBeInTheDocument()
    expect(screen.getByText(/Pérez/)).toBeInTheDocument()
    expect(screen.getByText(defaultUser.email)).toBeInTheDocument()
  })

  it('llama a logout al pulsar cerrar sesión', async () => {
    const user = userEvent.setup()
    const logout = vi.fn().mockResolvedValue(undefined)
    mockAuthState({ logout })

    render(
      <MemoryRouter>
        <NavMenu
          name={defaultUser.name}
          surname={defaultUser.surname}
          email={defaultUser.email}
        />
      </MemoryRouter>
    )

    await user.click(screen.getByRole('button', { expanded: false }))
    await user.click(screen.getByRole('button', { name: /cerrar sesión/i }))

    expect(logout).toHaveBeenCalledOnce()
  })
})
