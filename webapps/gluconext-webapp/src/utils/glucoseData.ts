import type { DataPoint, GlucoseData, GlucoseRoundedData } from '@/types/Data'

export function isGlucoseSeriesPoint(
  p: DataPoint
): p is GlucoseData | GlucoseRoundedData {
  return p.data_type === 'glucose' || p.data_type === 'glucose_rounded'
}

export function glucosePointTime(p: GlucoseData | GlucoseRoundedData): number {
  return p.data_type === 'glucose_rounded' ? p.measured_at_rounded : p.measured_at
}

export function initialRangeISO(): { startDate: string; endDate: string } {
  const end = new Date()
  const start = new Date(end)
  start.setDate(start.getDate() - 7)
  return { startDate: start.toISOString(), endDate: end.toISOString() }
}
