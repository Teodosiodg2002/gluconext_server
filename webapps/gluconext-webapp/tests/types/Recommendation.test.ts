import { describe, expect, it } from 'vitest'
import {
  ListRecommendationSchema,
  RecommendationResponseSchema,
  RecommendationSchema,
} from '@/types/Recommendation'
import { PATIENT_ID, ROW_ID, STUDY_ID } from '@tests/fixtures'

const validRecommendation = {
  id: ROW_ID,
  study_id: STUDY_ID,
  patient_id: PATIENT_ID,
  predicted_value: 98,
  recommendation_text: 'Mantener hidratación',
  created_at: 1_700_000_000_000,
}

describe('Recommendation schemas', () => {
  it('acepta una recomendación válida', () => {
    expect(RecommendationSchema.safeParse(validRecommendation).success).toBe(
      true
    )
  })

  // TFM (US #7, tarea #12)
  it('conserva la predicción de la que sale, y puede faltar', () => {
    const withSource = { ...validRecommendation, analytic_id: ROW_ID }
    expect(RecommendationSchema.parse(withSource).analytic_id).toBe(ROW_ID)
    expect(
      RecommendationSchema.safeParse({ ...withSource, analytic_id: null })
        .success
    ).toBe(true)
  })

  it('rechaza recommendation_text ausente', () => {
    const { recommendation_text: _recommendationText, ...incomplete } = validRecommendation
    expect(RecommendationSchema.safeParse(incomplete).success).toBe(false)
  })

  it('parsea respuesta con recommendations', () => {
    const response = { recommendations: [validRecommendation] }
    const result = RecommendationResponseSchema.safeParse(response)
    expect(result.success).toBe(true)
    if (result.success) {
      expect(ListRecommendationSchema.parse(result.data.recommendations)).toHaveLength(
        1
      )
    }
  })
})
