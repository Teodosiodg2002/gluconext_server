import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { toast } from 'react-toastify'
import { STUDY_ID } from '@tests/fixtures'
import {
  API_BASE,
  doctorPatientsFixture,
} from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { resetPatientStore, renderDashboardPage } from '@tests/render'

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

async function selectPatientAna(user: ReturnType<typeof userEvent.setup>) {
  await waitFor(() => {
    expect(screen.getByLabelText(/^paciente$/i)).toBeInTheDocument()
  })
  await user.type(screen.getByLabelText(/^paciente$/i), 'Ana')
  await user.click(await screen.findByRole('button', { name: /Ana García/i }))
}

describe('DashboardPage', () => {
  beforeEach(() => {
    resetPatientStore()
    vi.mocked(toast.error).mockClear()
  })

  it('muestra el selector cuando los pacientes cargan', async () => {
    renderDashboardPage()

    expect(await screen.findByText(/paciente y estudio/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/^paciente$/i)).toBeInTheDocument()
  })

  it('pide seleccionar paciente y estudio antes de mostrar datos', async () => {
    renderDashboardPage()

    await waitFor(() => {
      expect(screen.getByText(/paciente y estudio/i)).toBeInTheDocument()
    })

    expect(
      screen.getByText(/selecciona un paciente y un estudio para ver los datos/i)
    ).toBeInTheDocument()
  })

  it('muestra error si falla la carga de pacientes', async () => {
    server.use(
      http.get(`${API_BASE}/my-patients`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    renderDashboardPage()

    expect(
      await screen.findByText(/error al cargar los datos/i)
    ).toBeInTheDocument()
  })

  it('muestra últimos datos de glucosa tras seleccionar paciente', async () => {
    const user = userEvent.setup()
    renderDashboardPage()

    await selectPatientAna(user)

    expect(await screen.findByText(/110/)).toBeInTheDocument()
    expect(screen.getByText(/mg\/dL/)).toBeInTheDocument()
  })

  it('muestra toast si se navega sin paciente ni estudio', async () => {
    const user = userEvent.setup()
    renderDashboardPage()

    await waitFor(() => {
      expect(screen.getByText(/resumen de glucosa/i)).toBeInTheDocument()
    })

    await user.click(screen.getByText(/resumen de glucosa/i))

    expect(toast.error).toHaveBeenCalledWith(
      'Selecciona un paciente y un estudio para ver los datos'
    )
  })

  it('navega a glucosa con paciente y estudio seleccionados', async () => {
    const user = userEvent.setup()
    renderDashboardPage()

    await selectPatientAna(user)

    await waitFor(() => {
      expect(screen.getByText(/110/)).toBeInTheDocument()
    })

    await user.click(screen.getByText(/resumen de glucosa/i))

    expect(
      await screen.findByText('Página de glucosa')
    ).toBeInTheDocument()
    expect(toast.error).not.toHaveBeenCalled()
  })

  it('permite cambiar el estudio en el selector', async () => {
    server.use(
      http.get(`${API_BASE}/my-patients`, () =>
        HttpResponse.json([
          ...doctorPatientsFixture,
          {
            id: 'ps-2',
            patient: doctorPatientsFixture[0].patient,
            study: { id: 'study-2', name: 'Estudio B' },
          },
        ])
      )
    )

    const user = userEvent.setup()
    renderDashboardPage()

    await selectPatientAna(user)

    const studySelect = screen.getByLabelText(/^estudio$/i)
    await user.selectOptions(studySelect, 'study-2')

    expect(studySelect).toHaveValue('study-2')
    expect(studySelect).not.toHaveValue(STUDY_ID)
  })
})
