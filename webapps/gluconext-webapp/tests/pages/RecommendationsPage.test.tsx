import '@tests/mocks/auth'

import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, screen, waitFor } from '@testing-library/react'
import { toast } from 'react-toastify'
import {
  LINEAR_ID,
  MODEL_ID,
  PATIENT_ID,
  ROW_ID,
  STUDY_ID,
  threePredictions,
} from '@tests/fixtures'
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

// TFM (US #7, tareas #12 y #14): un aviso y las predicciones que lo dan.
const highGlucose = (...analytic_ids: string[]) => ({
  id: ROW_ID,
  analytic_ids,
  study_id: STUDY_ID,
  patient_id: PATIENT_ID,
  predicted_value: 190,
  recommendation_text: 'Glucosa alta',
  created_at: 1_700_000_000_000,
})

const answerWith = (recommendations: object[], analytics?: object[]) =>
  server.use(
    http.post(`${API_BASE}/recommendations-queries`, () =>
      HttpResponse.json({ recommendations })
    ),
    http.post(`${API_BASE}/analytics-queries`, () =>
      analytics
        ? HttpResponse.json({ analytics })
        : HttpResponse.json(null, { status: 503 })
    )
  )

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

  it('enseña un solo aviso y dice todas las predicciones que coinciden', async () => {
    answerWith([highGlucose(LINEAR_ID, MODEL_ID)], threePredictions)

    renderRecommendationsPage()

    expect(
      await screen.findByText('Según: Lineal y Modelo del paciente (modelo-2)')
    ).toBeInTheDocument()
    expect(screen.getAllByText('Glucosa alta')).toHaveLength(1)
  })

  it('si solo avisa una predicción, dice cuál', async () => {
    answerWith([highGlucose(LINEAR_ID)], threePredictions)

    renderRecommendationsPage()

    expect(await screen.findByText('Según: Lineal')).toBeInTheDocument()
  })

  it('si no encuentra la predicción, la recomendación sale igual y sin origen', async () => {
    answerWith([highGlucose(ROW_ID)], threePredictions)

    renderRecommendationsPage()

    expect(await screen.findByText('Glucosa alta')).toBeInTheDocument()
    expect(screen.queryByText(/^Según/)).not.toBeInTheDocument()
  })

  it('si fallan las predicciones, las recomendaciones salen igual', async () => {
    answerWith([highGlucose(LINEAR_ID)])

    renderRecommendationsPage()

    expect(await screen.findByText('Glucosa alta')).toBeInTheDocument()
    expect(screen.queryByText(/^Según/)).not.toBeInTheDocument()
    expect(
      screen.queryByText(/error al cargar los datos/i)
    ).not.toBeInTheDocument()
  })

  it('pide las predicciones con una hora de margen por cada lado', async () => {
    const ranges: Record<string, { startDate: string; endDate: string }> = {}
    const remember = (name: string, answer: object) =>
      http.post(`${API_BASE}/${name}`, async ({ request }) => {
        ranges[name] = (await request.json()) as (typeof ranges)[string]
        return HttpResponse.json(answer)
      })
    server.use(
      remember('recommendations-queries', { recommendations: [] }),
      remember('analytics-queries', { analytics: [] })
    )

    renderRecommendationsPage()
    await waitFor(() => expect(Object.keys(ranges)).toHaveLength(2))

    const hoursBetween = (from: string, to: string) =>
      (new Date(to).getTime() - new Date(from).getTime()) / 3_600_000
    const shown = ranges['recommendations-queries']
    const asked = ranges['analytics-queries']
    expect(hoursBetween(asked.startDate, shown.startDate)).toBe(1)
    expect(hoursBetween(shown.endDate, asked.endDate)).toBe(1)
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
