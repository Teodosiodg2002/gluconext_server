import '@tests/mocks/auth'

import { describe, expect, it } from 'vitest'
import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { renderAppLayout } from '@tests/render'

describe('AppLayout', () => {
  it('muestra carga mientras isLoading es true', () => {
    renderAppLayout({ auth: { isLoading: true } })

    expect(screen.getByText('Cargando...')).toBeInTheDocument()
  })

  it('redirige a login si no está autenticado', () => {
    renderAppLayout({ auth: { isAuthenticated: false, isLoading: false } })

    expect(screen.getByText('Página de login')).toBeInTheDocument()
  })

  it('muestra cabecera, contenido y pie cuando está autenticado', () => {
    renderAppLayout({
      outlet: <p>Panel principal</p>,
    })

    expect(screen.getByText('Panel principal')).toBeInTheDocument()
    expect(screen.getByText(/todos los derechos reservados/i)).toBeInTheDocument()
    expect(screen.getByAltText(/logo de gluconext/i)).toBeInTheDocument()
  })

  it('no muestra el botón volver en el dashboard', () => {
    renderAppLayout({ route: '/' })

    expect(screen.queryByRole('button', { name: /volver/i })).not.toBeInTheDocument()
  })

  it('muestra el botón volver fuera del dashboard', async () => {
    const user = userEvent.setup()
    renderAppLayout({
      route: '/glucose-data/study-1/patient-1',
    })

    const backButton = screen.getByRole('button', { name: /volver/i })
    expect(backButton).toBeInTheDocument()

    await user.click(backButton)

    expect(screen.queryByRole('button', { name: /volver/i })).not.toBeInTheDocument()
    expect(screen.getByText('Contenido de prueba')).toBeInTheDocument()
  })
})
