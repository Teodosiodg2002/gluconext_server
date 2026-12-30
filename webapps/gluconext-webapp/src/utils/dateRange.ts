export type DateRangeISO = {
  startDate: string
  endDate: string
}

type DateRangeOffset = {
  days?: number
  hours?: number
  minutes?: number
}

export function dateRangeISO(offset: DateRangeOffset): DateRangeISO {
  const end = new Date()
  const start = new Date(end)

  if (offset.days !== undefined) {
    start.setDate(start.getDate() - offset.days)
  }
  if (offset.hours !== undefined) {
    start.setHours(start.getHours() - offset.hours)
  }
  if (offset.minutes !== undefined) {
    start.setMinutes(start.getMinutes() - offset.minutes)
  }

  return { startDate: start.toISOString(), endDate: end.toISOString() }
}

/** Rango por defecto en páginas de datos (últimos 7 días). */
export function defaultPageRangeISO(): DateRangeISO {
  return dateRangeISO({ hours: 1 })
}

/** TFM (US #7, tarea #12): mueve una fecha las horas que se le digan (negativas, hacia atrás). */
export function addHoursISO(dateISO: string, hours: number): string {
  const date = new Date(dateISO)
  date.setTime(date.getTime() + hours * 60 * 60 * 1000)
  return date.toISOString()
}

/**
 * TFM (US #7, tarea #12): rango por defecto de «Analíticas». Acaba una hora por delante porque
 * las predicciones son para más tarde, y la lineal se busca por la hora que predice.
 */
export function analyticsPageRangeISO(): DateRangeISO {
  const { startDate, endDate } = defaultPageRangeISO()
  return { startDate, endDate: addHoursISO(endDate, 1) }
}

/** Rango del widget "Últimos datos" del dashboard (últimos 30 minutos). */
export function dashboardRecentRangeISO(): DateRangeISO {
  return dateRangeISO({ minutes: 30 })
}

export function toDatetimeLocalValue(date: Date): string {
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const h = String(date.getHours()).padStart(2, '0')
  const min = String(date.getMinutes()).padStart(2, '0')
  return `${y}-${m}-${day}T${h}:${min}`
}
