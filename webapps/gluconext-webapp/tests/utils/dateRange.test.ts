import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import {
  addHoursISO,
  analyticsPageRangeISO,
  dashboardRecentRangeISO,
  dateRangeISO,
  defaultPageRangeISO,
  toDatetimeLocalValue,
} from '@/utils/dateRange'

describe('dateRangeISO', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-06-04T12:00:00.000Z'))
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('calcula un rango en días', () => {
    const { startDate, endDate } = dateRangeISO({ days: 7 })
    expect(endDate).toBe('2025-06-04T12:00:00.000Z')
    expect(startDate).toBe('2025-05-28T12:00:00.000Z')
  })

  it('calcula un rango en minutos para el dashboard', () => {
    const { startDate, endDate } = dashboardRecentRangeISO()
    expect(endDate).toBe('2025-06-04T12:00:00.000Z')
    expect(startDate).toBe('2025-06-04T11:30:00.000Z')
  })

  it('usa 1 hora como rango por defecto de página', () => {
    const { startDate, endDate } = defaultPageRangeISO()
    expect(endDate).toBe('2025-06-04T12:00:00.000Z')
    expect(startDate).toBe('2025-06-04T11:00:00.000Z')
  })

  // TFM (US #7, tarea #12)
  it('en «Analíticas» acaba una hora por delante, para que salga la lineal', () => {
    const { startDate, endDate } = analyticsPageRangeISO()
    expect(endDate).toBe('2025-06-04T13:00:00.000Z')
    expect(startDate).toBe('2025-06-04T11:00:00.000Z')
  })
})

// TFM (US #7, tarea #12)
describe('addHoursISO', () => {
  it('suma y resta horas, también al cambiar de día', () => {
    expect(addHoursISO('2025-06-04T23:30:00.000Z', 1)).toBe(
      '2025-06-05T00:30:00.000Z'
    )
    expect(addHoursISO('2025-06-04T00:30:00.000Z', -1)).toBe(
      '2025-06-03T23:30:00.000Z'
    )
  })
})

describe('toDatetimeLocalValue', () => {
  it('formatea fecha para input datetime-local', () => {
    expect(toDatetimeLocalValue(new Date('2025-06-04T09:05:00'))).toBe(
      '2025-06-04T09:05',
    )
  })
})
