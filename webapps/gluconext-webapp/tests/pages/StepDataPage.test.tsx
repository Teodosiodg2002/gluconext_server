import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, screen, waitFor } from '@testing-library/react'
import { toast } from 'react-toastify'
import { baseDataFields } from '@tests/fixtures'
import { API_BASE } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderStepDataPage } from '@tests/render'

const stepDataFixture = {
  ...baseDataFields,
  unit: 'pasos',
  data_type: 'step' as const,
  step_count: 8500,
}

function useStepDataHandler() {
  server.use(
    http.post(`${API_BASE}/data-queries`, async ({ request }) => {
      const body = (await request.json()) as { dataTypes: string[] }
      return HttpResponse.json({
        data: body.dataTypes.includes('step') ? [stepDataFixture] : [],
      })
    })
  )
}

vi.mock('@mui/x-charts', () => ({
  LineChart: () => <div data-testid="step-line-chart" />,
}))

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

describe('StepDataPage', () => {
  beforeEach(() => {
    vi.mocked(toast.error).mockClear()
    useStepDataHandler()
  })

  it('muestra filtros, paciente y datos de pasos', async () => {
    renderStepDataPage()

    expect(
      await screen.findByRole('region', {
        name: /filtros por rango de fechas — pasos/i,
      })
    ).toBeInTheDocument()

    expect(await screen.findByText(/estudio: estudio a/i)).toBeInTheDocument()
    expect(screen.getByText(/paciente: ana garcía/i)).toBeInTheDocument()
    expect(await screen.findByText(/8500/)).toBeInTheDocument()
    expect(screen.getByTestId('step-line-chart')).toBeInTheDocument()
  })

  it('solicita solo datos de tipo step al BFF', async () => {
    let dataTypes: string[] = []

    server.use(
      http.post(`${API_BASE}/data-queries`, async ({ request }) => {
        const body = (await request.json()) as { dataTypes: string[] }
        dataTypes = body.dataTypes
        return HttpResponse.json({ data: [stepDataFixture] })
      })
    )

    renderStepDataPage()

    await screen.findByText(/8500/)

    expect(dataTypes).toEqual(['step'])
  })

  it('muestra error cuando falla la carga de datos', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    renderStepDataPage()

    expect(
      await screen.findByText(/error al cargar los datos/i)
    ).toBeInTheDocument()
  })

  it('muestra mensaje si no hay datos en el período', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json({ data: [] })
      )
    )

    renderStepDataPage()

    expect(
      await screen.findByText(/no hay datos en el período seleccionado/i)
    ).toBeInTheDocument()
  })

  it('muestra toast si la fecha de inicio es posterior a la de fin', async () => {
    renderStepDataPage()

    await screen.findByRole('region', {
      name: /filtros por rango de fechas — pasos/i,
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
    renderStepDataPage({ route: '/step-data-sin-params' })

    expect(
      await screen.findByText(
        /selecciona un paciente y un estudio para ver los datos/i
      )
    ).toBeInTheDocument()
  })
})
