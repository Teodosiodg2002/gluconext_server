import { describe, expect, it } from 'vitest'
import { formatChartAxisTimestamp } from '@/utils/chartAxisValueFormatter'
import type { AxisValueFormatterContext } from '@mui/x-charts'

const timestamp = Date.UTC(2025, 5, 4, 14, 30, 45)

describe('formatChartAxisTimestamp', () => {
  it('formatea solo hora en ticks del eje', () => {
    const context = { location: 'tick' } as AxisValueFormatterContext
    const formatted = formatChartAxisTimestamp(timestamp, context)

    expect(formatted).toMatch(/\d{2}:\d{2}/)
    expect(formatted).not.toMatch(/2025/)
  })

  it('formatea fecha y hora fuera de ticks (p. ej. tooltip)', () => {
    const context = { location: 'tooltip' } as AxisValueFormatterContext
    const formatted = formatChartAxisTimestamp(timestamp, context)

    expect(formatted).toContain('2025')
    expect(formatted).toMatch(/jun/i)
    expect(formatted).toMatch(/\d{2}:\d{2}:\d{2}/)
  })
})
