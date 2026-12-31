// TFM (US #7, tarea #12): cómo se enseñan las predicciones en la web.
import { ANALYTICS_SERIES } from '@/constants/analyticsTypes'
import type { AnalyticsArray, AnalyticsPoint } from '@/types/Analytics'

/** Nombre de una predicción. La del modelo del paciente dice también qué modelo la hizo. */
export function analyticsLabel(point: AnalyticsPoint): string {
  const label =
    ANALYTICS_SERIES.find((series) => series.code === point.analytics_type)
      ?.label ?? point.analytics_type
  return point.analytics_type === 'glucose_model'
    ? `${label} (${point.model_name})`
    : label
}

/** Valor con dos decimales como mucho. */
export function formatPrediction(value: number): string {
  return `${Number(value.toFixed(2))} mg/dL`
}

/**
 * Datos de la gráfica: las horas de todas las predicciones y una línea por tipo.
 * Cada línea lleva `null` en las horas de las demás, para que no se unan entre sí.
 */
export function buildAnalyticsChart(analytics: AnalyticsArray | undefined) {
  const points = [...(analytics ?? [])].sort(
    (a, b) => a.predicted_at - b.predicted_at
  )
  return {
    times: points.map((point) => point.predicted_at),
    series: ANALYTICS_SERIES.map(({ code, label, color }) => ({
      id: code,
      label,
      color,
      data: points.map((point) =>
        point.analytics_type === code ? point.predicted_value : null
      ),
    })).filter((line) => line.data.some((value) => value !== null)),
  }
}

/**
 * TFM (US #7, tareas #12 y #14): nombres de las predicciones de las que sale una recomendación, p. ej.
 * «Lineal y Modelo del paciente (modelo-2)». Siempre en el mismo orden y sin repetir; las que no encuentra, no salen.
 */
export function findAnalyticsSources(
  analyticIds: string[],
  analytics: AnalyticsArray | undefined
): string | undefined {
  const sources = (analytics ?? []).filter((point) => analyticIds.includes(point.id))
  const labels = ANALYTICS_SERIES.flatMap(({ code }) =>
    sources.filter((point) => point.analytics_type === code).map(analyticsLabel)
  )
  return new Intl.ListFormat('es').format(new Set(labels)) || undefined
}
