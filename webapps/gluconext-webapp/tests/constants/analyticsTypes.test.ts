import { describe, expect, it } from 'vitest'
import { resolveAnalyticsTypesForRequest } from '@/constants/analyticsTypes'

describe('resolveAnalyticsTypesForRequest', () => {
  it('devuelve los tres tipos cuando el filtro es all', () => {
    expect(resolveAnalyticsTypesForRequest('all')).toEqual([
      'glucose_mean',
      'glucose_weight_linear',
      'glucose_model',
    ])
  })

  // TFM (US #7, tarea #12)
  it('devuelve solo la del modelo del paciente', () => {
    expect(resolveAnalyticsTypesForRequest('glucose_model')).toEqual([
      'glucose_model',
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
