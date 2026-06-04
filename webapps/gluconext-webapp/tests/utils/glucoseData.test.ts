import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { DataPoint } from '@/types/Data'
import { baseDataFields } from '@tests/fixtures'
import {
  glucosePointTime,
  initialRangeISO,
  isGlucoseSeriesPoint,
} from '@/utils/glucoseData'

describe('isGlucoseSeriesPoint', () => {
  it('identifica glucosa y glucosa redondeada', () => {
    const glucose: DataPoint = {
      ...baseDataFields,
      data_type: 'glucose',
      glucose_value: 100,
    }
    const rounded: DataPoint = {
      ...baseDataFields,
      data_type: 'glucose_rounded',
      glucose_value: 100,
      measured_at_rounded: 1_700_000_100_000,
    }
    const step: DataPoint = {
      ...baseDataFields,
      data_type: 'step',
      step_count: 50,
    }

    expect(isGlucoseSeriesPoint(glucose)).toBe(true)
    expect(isGlucoseSeriesPoint(rounded)).toBe(true)
    expect(isGlucoseSeriesPoint(step)).toBe(false)
  })
})

describe('glucosePointTime', () => {
  it('usa measured_at para glucosa normal', () => {
    const point = {
      ...baseDataFields,
      data_type: 'glucose' as const,
      glucose_value: 90,
    }
    expect(glucosePointTime(point)).toBe(baseDataFields.measured_at)
  })

  it('usa measured_at_rounded para glucosa redondeada', () => {
    const roundedAt = 1_700_000_500_000
    const point = {
      ...baseDataFields,
      data_type: 'glucose_rounded' as const,
      glucose_value: 90,
      measured_at_rounded: roundedAt,
    }
    expect(glucosePointTime(point)).toBe(roundedAt)
  })
})

describe('initialRangeISO', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-06-04T12:00:00.000Z'))
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('devuelve un rango de 7 días hasta ahora', () => {
    const { startDate, endDate } = initialRangeISO()
    expect(endDate).toBe('2025-06-04T12:00:00.000Z')
    expect(startDate).toBe('2025-05-28T12:00:00.000Z')
  })
})
