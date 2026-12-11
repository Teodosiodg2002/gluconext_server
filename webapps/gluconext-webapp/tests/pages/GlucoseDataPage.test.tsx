import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { toast } from 'react-toastify'
import { baseDataFields } from '@tests/fixtures'
import { API_BASE } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderGlucoseDataPage } from '@tests/render'

vi.mock('@mui/x-charts', () => ({
  LineChart: () => <div data-testid="glucose-line-chart" />,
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

describe('GlucoseDataPage', () => {
  beforeEach(() => {
    vi.mocked(toast.error).mockClear()
  })

  it('muestra filtros, paciente y datos de glucosa', async () => {
    renderGlucoseDataPage()

    expect(
      await screen.findByRole('region', {
        name: /filtros por rango de fechas — glucosa/i,
      })
    ).toBeInTheDocument()

    expect(await screen.findByText(/estudio: estudio a/i)).toBeInTheDocument()
    expect(screen.getByText(/paciente: ana garcía/i)).toBeInTheDocument()
    expect(await screen.findByText(/110/)).toBeInTheDocument()
    expect(screen.getByTestId('glucose-line-chart')).toBeInTheDocument()
  })

  // TFM (US #2): una lectura antigua sin unidad no debe impedir ver las demás.
  it('muestra las lecturas antiguas sin unidad junto a las nuevas', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json({
          data: [
            { ...baseDataFields, data_type: 'glucose', glucose_value: 110 },
            {
              ...baseDataFields,
              id: '44444444-4444-4444-8444-444444444444',
              unit: null,
              data_type: 'glucose',
              glucose_value: 105,
            },
          ],
        })
      )
    )

    renderGlucoseDataPage()

    expect(await screen.findByText('110 mg/dL')).toBeInTheDocument()
    expect(screen.getByText('105 (sin unidad)')).toBeInTheDocument()
    expect(
      screen.queryByText(/error al cargar los datos/i)
    ).not.toBeInTheDocument()
  })

  it('muestra error cuando falla la carga de datos', async () => {
    server.use(
      http.post(`${API_BASE}/data-queries`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    renderGlucoseDataPage()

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

    renderGlucoseDataPage()

    expect(
      await screen.findByText(/no hay datos en el período seleccionado/i)
    ).toBeInTheDocument()
  })

  it('muestra toast si la fecha de inicio es posterior a la de fin', async () => {
    renderGlucoseDataPage()

    await screen.findByRole('region', {
      name: /filtros por rango de fechas — glucosa/i,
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

  it('pide solo glucosa al cambiar el tipo de dato', async () => {
    const requestedTypes: string[][] = []

    server.use(
      http.post(`${API_BASE}/data-queries`, async ({ request }) => {
        const body = (await request.json()) as { dataTypes: string[] }
        requestedTypes.push(body.dataTypes)
        return HttpResponse.json({
          data: [
            {
              ...baseDataFields,
              data_type: 'glucose',
              glucose_value: 99,
            },
          ],
        })
      })
    )

    const user = userEvent.setup()
    renderGlucoseDataPage()

    await screen.findByText(/110|99/)

    await user.selectOptions(
      screen.getByLabelText(/tipo de glucosa/i),
      'glucose'
    )

    await waitFor(() => {
      expect(requestedTypes.some((t) => t.join() === 'glucose')).toBe(true)
    })
  })

  it('pide seleccionar paciente si faltan parámetros de ruta', async () => {
    renderGlucoseDataPage({ route: '/glucose-data-sin-params' })

    expect(
      await screen.findByText(
        /selecciona un paciente y un estudio para ver los datos/i
      )
    ).toBeInTheDocument()
  })
})
