import { describe, expect, it } from 'vitest'
import {
  DataArraySchema,
  DataPointSchema,
  GlucoseRoundedSchema,
  GlucoseSchema,
  StepSchema,
} from '@/types/Data'
import { baseDataFields } from '@tests/fixtures'

describe('Data schemas', () => {
  it('acepta un punto de glucosa válido', () => {
    const point = {
      ...baseDataFields,
      data_type: 'glucose' as const,
      glucose_value: 120,
    }
    expect(GlucoseSchema.safeParse(point).success).toBe(true)
    expect(DataPointSchema.safeParse(point).success).toBe(true)
  })

  it('acepta un punto de pasos válido', () => {
    const point = {
      ...baseDataFields,
      data_type: 'step' as const,
      step_count: 500,
    }
    expect(StepSchema.safeParse(point).success).toBe(true)
    expect(DataPointSchema.safeParse(point).success).toBe(true)
  })

  it('acepta glucosa redondeada con measured_at_rounded', () => {
    const point = {
      ...baseDataFields,
      data_type: 'glucose_rounded' as const,
      glucose_value: 118,
      measured_at_rounded: 1_700_000_300_000,
    }
    expect(GlucoseRoundedSchema.safeParse(point).success).toBe(true)
    expect(DataPointSchema.safeParse(point).success).toBe(true)
  })

  // TFM (US #2): las lecturas de glucosa anteriores a la US #2 no tienen unidad guardada.
  it('acepta glucosa sin unidad (lecturas antiguas)', () => {
    const point = {
      ...baseDataFields,
      unit: null,
      data_type: 'glucose' as const,
      glucose_value: 105,
    }
    expect(GlucoseSchema.safeParse(point).success).toBe(true)
    expect(DataPointSchema.safeParse(point).success).toBe(true)
  })

  it('rechaza pasos sin unidad', () => {
    const point = {
      ...baseDataFields,
      unit: null,
      data_type: 'step' as const,
      step_count: 500,
    }
    expect(DataPointSchema.safeParse(point).success).toBe(false)
  })

  it('rechaza data_type desconocido en la unión discriminada', () => {
    const point = {
      ...baseDataFields,
      data_type: 'unknown',
      glucose_value: 100,
    }
    expect(DataPointSchema.safeParse(point).success).toBe(false)
  })

  it('rechaza id que no es UUID', () => {
    const point = {
      ...baseDataFields,
      id: 'not-a-uuid',
      data_type: 'glucose' as const,
      glucose_value: 100,
    }
    expect(GlucoseSchema.safeParse(point).success).toBe(false)
  })

  it('parsea un array heterogéneo de mediciones', () => {
    const data = [
      {
        ...baseDataFields,
        data_type: 'glucose' as const,
        glucose_value: 90,
      },
      {
        ...baseDataFields,
        id: '44444444-4444-4444-8444-444444444444',
        data_type: 'step' as const,
        step_count: 1200,
      },
    ]
    const result = DataArraySchema.safeParse(data)
    expect(result.success).toBe(true)
    if (result.success) {
      expect(result.data).toHaveLength(2)
    }
  })
})
