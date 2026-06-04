import { describe, expect, it } from 'vitest'
import { formatLocaleDate } from '@/utils/formatDate'

describe('formatLocaleDate', () => {
  it('formatea timestamp numérico en español', () => {
    const formatted = formatLocaleDate(
      Date.UTC(2025, 5, 4, 14, 30, 45)
    )
    expect(formatted).toContain('2025')
    expect(formatted).toMatch(/jun/i)
    expect(formatted).toMatch(/\d{2}:\d{2}:\d{2}/)
  })

  it('acepta cadena ISO', () => {
    const formatted = formatLocaleDate('2025-06-04T14:30:45.000Z')
    expect(formatted).toContain('2025')
  })
})
