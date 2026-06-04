import { describe, expect, it } from 'vitest'
import { resolveGlucoseDataTypesForRequest } from '@/constants/glucoseDataTypes'

describe('resolveGlucoseDataTypesForRequest', () => {
  it('devuelve ambos tipos cuando el filtro es all', () => {
    expect(resolveGlucoseDataTypesForRequest('all')).toEqual([
      'glucose',
      'glucose_rounded',
    ])
  })

  it('devuelve un solo tipo para glucosa', () => {
    expect(resolveGlucoseDataTypesForRequest('glucose')).toEqual(['glucose'])
  })

  it('devuelve un solo tipo para glucosa redondeada', () => {
    expect(resolveGlucoseDataTypesForRequest('glucose_rounded')).toEqual([
      'glucose_rounded',
    ])
  })
})
