import { DateRangeFilterCard } from '@/components/DateRangeFilterCard'
import DateDataListCard from '@/components/DateDataListCard'
import StudyPatientCard from '@/components/StudyPatientCard'
import {
  ANALYTICS_TYPES,
  type AnalyticsTypeCode,
  resolveAnalyticsTypesForRequest,
} from '@/constants/analyticsTypes'
import useAnalytics from '@/hooks/useAnalytics'
import useDateRangeFilter from '@/hooks/useDateRangeFilter'
import { formatChartAxisTimestamp } from '@/utils/chartAxisValueFormatter'
import { defaultPageRangeISO, toDatetimeLocalValue } from '@/utils/dateRange'
import { LineChart } from '@mui/x-charts'
import { useMemo, useState, type ChangeEvent } from 'react'
import { useParams } from 'react-router-dom'

export const AnalyticsPage = () => {
  const study = useParams().study
  const patient = useParams().patient

  const { startDate, endDate, handleStartDateChange, handleEndDateChange } =
    useDateRangeFilter(defaultPageRangeISO)
  const [analytic, setAnalytic] = useState<AnalyticsTypeCode>('all')

  const analyticsTypesQuery = resolveAnalyticsTypesForRequest(analytic)

  const {
    data: analytics,
    isLoading: isLoadingAnalyticsData,
    isError: isErrorAnalyticsData,
  } = useAnalytics(
    patient ?? '',
    study ?? '',
    startDate,
    endDate,
    analyticsTypesQuery,
  )

  const chartPoints = useMemo(() => {
    if (!analytics?.length) return []
    return [...analytics].sort((a, b) => a.predicted_at - b.predicted_at)
  }, [analytics])

  const last10Analytics = useMemo(() => {
    if (!analytics?.length) return []
    return [...analytics]
      .sort((a, b) => b.predicted_at - a.predicted_at)
      .slice(0, 10)
  }, [analytics])

  const handleAnalyticChange = (e: ChangeEvent<HTMLSelectElement>) => {
    setAnalytic(e.target.value as AnalyticsTypeCode)
  }

  return (
    <div className="p-4">
      <DateRangeFilterCard
        idPrefix="analytics"
        ariaLabel="Filtros de analíticas"
        startValue={toDatetimeLocalValue(new Date(startDate))}
        endValue={toDatetimeLocalValue(new Date(endDate))}
        onStartChange={handleStartDateChange}
        onEndChange={handleEndDateChange}
        extraControls={
          <>
            <label
              htmlFor="analytics-type-select"
              className="block text-sm font-medium text-gray-700"
            >
              Tipo de analítica
            </label>
            <select
              id="analytics-type-select"
              value={analytic}
              onChange={handleAnalyticChange}
              className="mt-1.5 block w-full rounded-xl border border-gray-200 bg-gray-50/80 px-3 py-2.5 text-sm text-gray-900 shadow-inner transition focus:border-teal-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
            >
              {ANALYTICS_TYPES.map((type) => (
                <option key={type.code} value={type.code}>
                  {type.name}
                </option>
              ))}
            </select>
          </>
        }
      />

      <div className="flex flex-col items-center">
        <h2 className="mb-4 text-xl font-bold">Analytics</h2>
        <StudyPatientCard studyId={study} patientId={patient} />
        <div className="w-1/4">
          <div className="rounded-lg bg-gray-100 p-4 px-6 text-center shadow-lg">
            {(!patient || !study) && (
              <div className="text-gray-500">
                Selecciona un paciente y un estudio para ver los datos
              </div>
            )}
            {isLoadingAnalyticsData && <div>Cargando...</div>}
            {(isErrorAnalyticsData || !last10Analytics) && (
              <div>Error al cargar los datos</div>
            )}
            {last10Analytics && (
              <DateDataListCard
                dataItems={last10Analytics.map((data) => ({
                  id: data.id,
                  date: data.predicted_at,
                  data: data.predicted_value.toString() + 'mg/dL',
                }))}
              />
            )}
          </div>
        </div>
      </div>

      {chartPoints.length > 0 ? (
        <div className="flex flex-col items-center">
          <LineChart
            xAxis={[
              {
                tickLabelInterval: () => true,
                tickLabelStyle: { angle: -45 },
                label: 'Fecha',
                position: 'bottom',
                data: chartPoints.map((data) => data.predicted_at),
                height: 100,
                valueFormatter: formatChartAxisTimestamp,
              },
            ]}
            series={[
              {
                data: chartPoints.map((data) => data.predicted_value),
              },
            ]}
            height={400}
            width={800}
            colors={['teal']}
            title="Analíticas"
            yAxis={[{ label: 'Analíticas' }]}
          />
        </div>
      ) : null}
    </div>
  )
}
