// TFM (US #7, tarea #12)
import { describe, expect, it } from 'vitest'
import {
  analyticsLabel,
  buildAnalyticsChart,
  findAnalyticsSources,
  formatPrediction,
} from '@/utils/analyticsData'
import type { AnalyticsArray } from '@/types/Analytics'
import { LINEAR_ID, MEAN_ID, MODEL_ID, threePredictions } from '@tests/fixtures'

const [mean, linear, model] = threePredictions as AnalyticsArray

describe('analyticsLabel', () => {
  it('da a cada predicción su nombre, y a la del modelo le añade cuál es', () => {
    expect(analyticsLabel(mean)).toBe('Media')
    expect(analyticsLabel(linear)).toBe('Lineal')
    expect(analyticsLabel(model)).toBe('Modelo del paciente (modelo-2)')
  })
})

describe('formatPrediction', () => {
  it.each([
    [100, '100 mg/dL'],
    [147.875, '147.88 mg/dL'],
    [189.158935546875, '189.16 mg/dL'],
  ])('escribe %s con dos decimales como mucho', (value, text) => {
    expect(formatPrediction(value)).toBe(text)
  })
})

describe('buildAnalyticsChart', () => {
  it('da una línea a cada tipo, sin mezclar sus valores', () => {
    const { times, series } = buildAnalyticsChart(threePredictions as AnalyticsArray)

    expect(times).toEqual([
      mean.predicted_at,
      linear.predicted_at,
      model.predicted_at,
    ])
    expect(series.map(({ label, data }) => [label, data])).toEqual([
      ['Media', [147.875, null, null]],
      ['Lineal', [null, 198.84, null]],
      ['Modelo del paciente', [null, null, 189.158935546875]],
    ])
    expect(new Set(series.map((line) => line.color)).size).toBe(3)
  })

  it('no une dos predicciones distintas para la misma hora', () => {
    const { series } = buildAnalyticsChart([
      mean,
      { ...linear, predicted_at: mean.predicted_at },
    ])

    expect(series).toHaveLength(2)
    for (const line of series) {
      expect(line.data.filter((value) => value !== null)).toHaveLength(1)
    }
  })

  it('ordena por hora sin cambiar la lista recibida', () => {
    const received = [model, mean]
    expect(buildAnalyticsChart(received).times).toEqual([
      mean.predicted_at,
      model.predicted_at,
    ])
    expect(received).toEqual([model, mean])
  })

  it('no pone líneas de las predicciones que no hay', () => {
    expect(buildAnalyticsChart([linear]).series.map((l) => l.label)).toEqual([
      'Lineal',
    ])
    expect(buildAnalyticsChart(undefined)).toEqual({ times: [], series: [] })
  })
})

// TFM (US #7, tareas #12 y #14)
describe('findAnalyticsSources', () => {
  const analytics = threePredictions as AnalyticsArray
  const NOT_FOUND = '99999999-9999-4999-8999-999999999999'

  it('encuentra una predicción por su identificador', () => {
    expect(findAnalyticsSources([MEAN_ID], analytics)).toBe('Media')
    expect(findAnalyticsSources([LINEAR_ID], analytics)).toBe('Lineal')
    expect(findAnalyticsSources([MODEL_ID], analytics)).toBe(
      'Modelo del paciente (modelo-2)'
    )
  })

  it('dice todas las que coinciden, siempre en el mismo orden', () => {
    const both = 'Lineal y Modelo del paciente (modelo-2)'
    expect(findAnalyticsSources([LINEAR_ID, MODEL_ID], analytics)).toBe(both)
    expect(
      findAnalyticsSources([MODEL_ID, LINEAR_ID], [...analytics].reverse())
    ).toBe(both)
    expect(findAnalyticsSources([MODEL_ID, MEAN_ID, LINEAR_ID], analytics)).toBe(
      'Media, Lineal y Modelo del paciente (modelo-2)'
    )
  })

  it('no repite el nombre si hay dos predicciones del mismo tipo', () => {
    const again = { ...linear, id: NOT_FOUND }
    expect(
      findAnalyticsSources([LINEAR_ID, NOT_FOUND], [...analytics, again])
    ).toBe('Lineal')
  })

  it('no se inventa el origen si no la encuentra', () => {
    expect(findAnalyticsSources([NOT_FOUND], analytics)).toBeUndefined()
    expect(findAnalyticsSources([], analytics)).toBeUndefined()
    expect(findAnalyticsSources([MEAN_ID], undefined)).toBeUndefined()
    expect(findAnalyticsSources([NOT_FOUND, MEAN_ID], analytics)).toBe('Media')
  })
})
