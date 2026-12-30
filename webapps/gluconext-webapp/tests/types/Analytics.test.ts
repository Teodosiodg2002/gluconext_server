import { describe, expect, it } from 'vitest'
import {
  AnalyticsArraySchema,
  AnalyticsPointSchema,
  AnalyticsResponseSchema,
  GlucoseMeanAnalyticsDataSchema,
  GlucoseWeightLinearAnalyticsDataSchema,
} from '@/types/Analytics'
import { PATIENT_ID, ROW_ID, STUDY_ID } from '@tests/fixtures'

const baseAnalytics = {
  id: ROW_ID,
  study_id: STUDY_ID,
  patient_id: PATIENT_ID,
  predicted_value: 105.5,
  predicted_at: 1_700_000_000_000,
}

describe('Analytics schemas', () => {
  it('acepta glucose_mean', () => {
    const point = { ...baseAnalytics, analytics_type: 'glucose_mean' as const }
    expect(GlucoseMeanAnalyticsDataSchema.safeParse(point).success).toBe(true)
    expect(AnalyticsPointSchema.safeParse(point).success).toBe(true)
  })

  it('acepta glucose_weight_linear', () => {
    const point = {
      ...baseAnalytics,
      analytics_type: 'glucose_weight_linear' as const,
    }
    expect(GlucoseWeightLinearAnalyticsDataSchema.safeParse(point).success).toBe(
      true
    )
  })

  // TFM (US #7, tarea #12)
  it('acepta glucose_model solo si dice qué modelo la hizo', () => {
    const point = { ...baseAnalytics, analytics_type: 'glucose_model' as const }
    expect(AnalyticsPointSchema.safeParse(point).success).toBe(false)
    expect(
      AnalyticsPointSchema.parse({ ...point, model_name: 'modelo-2' })
    ).toMatchObject({ model_name: 'modelo-2' })
  })

  it('rechaza analytics_type inválido', () => {
    const point = { ...baseAnalytics, analytics_type: 'other' }
    expect(AnalyticsPointSchema.safeParse(point).success).toBe(false)
  })

  it('parsea respuesta del BFF con clave analytics', () => {
    const response = {
      analytics: [
        { ...baseAnalytics, analytics_type: 'glucose_mean' as const },
        {
          ...baseAnalytics,
          id: '55555555-5555-4555-8555-555555555555',
          analytics_type: 'glucose_weight_linear' as const,
        },
      ],
    }
    const result = AnalyticsResponseSchema.safeParse(response)
    expect(result.success).toBe(true)
    if (result.success) {
      expect(AnalyticsArraySchema.parse(result.data.analytics)).toHaveLength(2)
    }
  })
})
