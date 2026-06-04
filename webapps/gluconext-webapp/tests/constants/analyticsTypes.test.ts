import { describe, expect, it } from 'vitest'
import { resolveAnalyticsTypesForRequest } from '@/constants/analyticsTypes'

describe('resolveAnalyticsTypesForRequest', () => {
  it('devuelve ambos tipos cuando el filtro es all', () => {
    expect(resolveAnalyticsTypesForRequest('all')).toEqual([
      'glucose_mean',
      'glucose_weight_linear',
    ])
  })

  it('devuelve solo media', () => {
    expect(resolveAnalyticsTypesForRequest('glucose_mean')).toEqual([
      'glucose_mean',
    ])
  })

  it('devuelve solo regresión lineal', () => {
    expect(resolveAnalyticsTypesForRequest('glucose_weight_linear')).toEqual([
      'glucose_weight_linear',
    ])
  })
})
