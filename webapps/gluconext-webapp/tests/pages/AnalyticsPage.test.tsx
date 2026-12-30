import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { toast } from 'react-toastify'
import {
  PATIENT_ID,
  ROW_ID,
  STUDY_ID,
  threePredictions,
} from '@tests/fixtures'
import { API_BASE } from '@tests/msw/handlers'
import { server } from '@tests/msw/server'
import { renderAnalyticsPage } from '@tests/render'

// TFM (US #7, tarea #12): guarda lo que recibe la gráfica, para comprobar sus líneas y su eje.
const chartProps = vi.hoisted(() => ({
  last: undefined as
    | {
        xAxis: { min: number; max: number; scaleType: string }[]
        series: {
          label: string
          data: (number | null)[]
          connectNulls: boolean
          valueFormatter: (value: number | null) => string | null
        }[]
      }
    | undefined,
}))

vi.mock('@mui/x-charts', () => ({
  LineChart: (props: NonNullable<typeof chartProps.last>) => {
    chartProps.last = props
    return <div data-testid="analytics-line-chart" />
  },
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

describe('AnalyticsPage', () => {
  beforeEach(() => {
    vi.mocked(toast.error).mockClear()
  })

  it('muestra filtros, paciente, analíticas y gráfico', async () => {
    renderAnalyticsPage()

    expect(
      await screen.findByRole('region', { name: /filtros de analíticas/i })
    ).toBeInTheDocument()

    expect(await screen.findByText(/estudio: estudio a/i)).toBeInTheDocument()
    expect(screen.getByText(/paciente: ana garcía/i)).toBeInTheDocument()
    expect(await screen.findByText(/100/)).toBeInTheDocument()
    expect(screen.getByTestId('analytics-line-chart')).toBeInTheDocument()
  })

  it('solicita solo glucose_mean al cambiar el tipo de analítica', async () => {
    const requestedTypes: string[][] = []

    server.use(
      http.post(`${API_BASE}/analytics-queries`, async ({ request }) => {
        const body = (await request.json()) as { analyticsTypes: string[] }
        requestedTypes.push(body.analyticsTypes)
        return HttpResponse.json({
          analytics: [
            {
              id: ROW_ID,
              study_id: STUDY_ID,
              patient_id: PATIENT_ID,
              predicted_value: 105,
              predicted_at: 1_700_000_000_000,
              analytics_type: 'glucose_mean',
            },
          ],
        })
      })
    )

    const user = userEvent.setup()
    renderAnalyticsPage()

    await screen.findByText(/100|105/)

    await user.selectOptions(
      screen.getByLabelText(/tipo de analítica/i),
      'glucose_mean'
    )

    await waitFor(() => {
      expect(requestedTypes.some((t) => t.join() === 'glucose_mean')).toBe(true)
    })
  })

  // TFM (US #7, tarea #12)
  it('enseña las tres predicciones con su nombre y una línea para cada una', async () => {
    server.use(
      http.post(`${API_BASE}/analytics-queries`, () =>
        HttpResponse.json({ analytics: threePredictions })
      )
    )

    renderAnalyticsPage()

    expect(await screen.findByText('Media: 147.88 mg/dL')).toBeInTheDocument()
    expect(screen.getByText('Lineal: 198.84 mg/dL')).toBeInTheDocument()
    expect(
      screen.getByText('Modelo del paciente (modelo-2): 189.16 mg/dL')
    ).toBeInTheDocument()

    expect(chartProps.last?.series.map((line) => line.label)).toEqual([
      'Media',
      'Lineal',
      'Modelo del paciente',
    ])
    const [mean] = chartProps.last!.series
    expect(mean.data).toEqual([147.875, null, null])
    expect(mean.connectNulls).toBe(true)
    expect(mean.valueFormatter(147.875)).toBe('147.88 mg/dL')
    expect(mean.valueFormatter(null)).toBeNull()
  })

  it('si una Analytics no contesta, enseña las demás', async () => {
    server.use(
      http.post(`${API_BASE}/analytics-queries`, () =>
        HttpResponse.json({ analytics: threePredictions.slice(0, 2) })
      )
    )

    renderAnalyticsPage()

    expect(await screen.findByText(/^Media:/)).toBeInTheDocument()
    expect(screen.getByText(/^Lineal:/)).toBeInTheDocument()
    expect(screen.queryByText(/^Modelo del paciente/)).not.toBeInTheDocument()
    expect(chartProps.last?.series).toHaveLength(2)
  })

  it('al abrir pide las tres predicciones hasta una hora por delante', async () => {
    const requests: { endDate: string; analyticsTypes: string[] }[] = []
    server.use(
      http.post(`${API_BASE}/analytics-queries`, async ({ request }) => {
        requests.push((await request.json()) as (typeof requests)[number])
        return HttpResponse.json({ analytics: [] })
      })
    )

    renderAnalyticsPage()
    await screen.findByText(/no hay datos en el período seleccionado/i)

    expect(requests[0].analyticsTypes).toEqual([
      'glucose_mean',
      'glucose_weight_linear',
      'glucose_model',
    ])
    const minutesAhead =
      (new Date(requests[0].endDate).getTime() - Date.now()) / 60_000
    expect(minutesAhead).toBeGreaterThan(59)
    expect(minutesAhead).toBeLessThanOrEqual(60)
  })

  it('el eje va de fecha a fecha y se alarga si una predicción cae después', async () => {
    const late = Date.now() + 5 * 60 * 60 * 1000
    server.use(
      http.post(`${API_BASE}/analytics-queries`, () =>
        HttpResponse.json({
          analytics: [{ ...threePredictions[2], predicted_at: late }],
        })
      )
    )

    renderAnalyticsPage()
    await screen.findByTestId('analytics-line-chart')

    const [axis] = chartProps.last!.xAxis
    expect(axis.scaleType).toBe('time')
    expect(axis.max).toBe(late)
    expect(Math.round((Date.now() - axis.min) / 60_000)).toBe(60)
  })

  it('muestra error cuando falla la carga', async () => {
    server.use(
      http.post(`${API_BASE}/analytics-queries`, () =>
        HttpResponse.json(null, { status: 500 })
      )
    )

    renderAnalyticsPage()

    expect(
      await screen.findByText(/error al cargar los datos/i)
    ).toBeInTheDocument()
  })

  it('muestra mensaje si no hay analíticas en el período', async () => {
    server.use(
      http.post(`${API_BASE}/analytics-queries`, () =>
        HttpResponse.json({ analytics: [] })
      )
    )

    renderAnalyticsPage()

    expect(
      await screen.findByText(/no hay datos en el período seleccionado/i)
    ).toBeInTheDocument()
    expect(screen.queryByTestId('analytics-line-chart')).not.toBeInTheDocument()
  })

  it('muestra toast si la fecha de inicio es posterior a la de fin', async () => {
    renderAnalyticsPage()

    await screen.findByRole('region', { name: /filtros de analíticas/i })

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
    renderAnalyticsPage({ route: '/analytics-sin-params' })

    expect(
      await screen.findByText(
        /selecciona un paciente y un estudio para ver los datos/i
      )
    ).toBeInTheDocument()
  })
})
