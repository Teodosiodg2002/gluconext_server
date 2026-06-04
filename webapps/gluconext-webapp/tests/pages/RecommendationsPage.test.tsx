import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, screen } from '@testing-library/react'
import { toast } from 'react-toastify'
import { API_BASE } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderRecommendationsPage } from '@tests/render'

vi.mock('react-toastify', async (importOriginal) => {
  const actual = await importOriginal<typeof import('react-toastify')>()
  return {
    ...actual,
    toast: {
      ...actual.toast,
      error: vi.fn(),
      success: vi.fn(),
    },
  }
})

describe('RecommendationsPage', () => {
  beforeEach(() => {
    vi.mocked(toast.error).mockClear()
  })

  it('muestra filtros, paciente y recomendaciones', async () => {
    renderRecommendationsPage()

    expect(
      await screen.findByRole('region', {
        name: /filtros por rango de fechas — recomendaciones/i,
      })
    ).toBeInTheDocument()

    expect(await screen.findByText(/estudio: estudio a/i)).toBeInTheDocument()
    expect(screen.getByText(/paciente: ana garcía/i)).toBeInTheDocument()
    expect(await screen.findByText(/descansar/i)).toBeInTheDocument()
  })

  it('muestra error cuando falla la carga', async () => {
    server.use(
      http.post(`${API_BASE}/recommendations-queries`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    renderRecommendationsPage()

    expect(
      await screen.findByText(/error al cargar los datos/i)
    ).toBeInTheDocument()
  })

  it('muestra mensaje si no hay recomendaciones en el período', async () => {
    server.use(
      http.post(`${API_BASE}/recommendations-queries`, () =>
        HttpResponse.json({ recommendations: [] })
      )
    )

    renderRecommendationsPage()

    expect(
      await screen.findByText(/no hay datos en el período seleccionado/i)
    ).toBeInTheDocument()
  })

  it('muestra toast si la fecha de inicio es posterior a la de fin', async () => {
    renderRecommendationsPage()

    await screen.findByRole('region', {
      name: /filtros por rango de fechas — recomendaciones/i,
    })

    const startInput = screen.getByLabelText(/fecha y hora de inicio/i)
    const endInput = screen.getByLabelText(/fecha y hora de fin/i)

    fireEvent.change(startInput, { target: { value: '2025-06-01T08:00' } })
    fireEvent.change(endInput, { target: { value: '2025-06-10T12:00' } })
    vi.mocked(toast.error).mockClear()
    fireEvent.change(startInput, { target: { value: '2025-06-15T12:00' } })

    expect(toast.error).toHaveBeenCalledWith(
      'La fecha de inicio no puede ser mayor que la fecha de fin'
    )
  })

  it('pide seleccionar paciente si faltan parámetros de ruta', async () => {
    renderRecommendationsPage({ route: '/recommendations-sin-params' })

    expect(
      await screen.findByText(
        /selecciona un paciente y un estudio para ver los datos/i
      )
    ).toBeInTheDocument()
  })
})
