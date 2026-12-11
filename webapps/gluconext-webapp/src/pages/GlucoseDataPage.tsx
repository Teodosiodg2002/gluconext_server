import { DateRangeFilterCard } from '@/components/DateRangeFilterCard'
import DateDataListCard from '@/components/DateDataListCard'
import StudyPatientCard from '@/components/StudyPatientCard'
import {
  GLUCOSE_DATA_FILTER_OPTIONS,
  type GlucoseDataFilterCode,
  resolveGlucoseDataTypesForRequest,
} from '@/constants/glucoseDataTypes'
import useDateRangeFilter from '@/hooks/useDateRangeFilter'
import usePatientData from '@/hooks/usePatientData'
import type { GlucoseData, GlucoseRoundedData } from '@/types/Data'
import { formatChartAxisTimestamp } from '@/utils/chartAxisValueFormatter'
import { defaultPageRangeISO, toDatetimeLocalValue } from '@/utils/dateRange'
import {
  glucosePointTime,
  isGlucoseSeriesPoint,
} from '@/utils/glucoseData'
import { LineChart } from '@mui/x-charts'
import { useMemo, useState, type ChangeEvent } from 'react'
import { useParams } from 'react-router-dom'

export const GlucoseDataPage = () => {
  const study = useParams().study
  const patient = useParams().patient

  const { startDate, endDate, handleStartDateChange, handleEndDateChange } =
    useDateRangeFilter(defaultPageRangeISO)
  const [glucoseDataKind, setGlucoseDataKind] =
    useState<GlucoseDataFilterCode>('all')

  const dataTypesQuery = resolveGlucoseDataTypesForRequest(glucoseDataKind)

  const {
    data: dataPatientData,
    isLoading: isLoadingPatientData,
    isError: isErrorPatientData,
  } = usePatientData(
    patient ?? '',
    study ?? '',
    startDate,
    endDate,
    dataTypesQuery,
  )

  const lastPatientData = useMemo((): (GlucoseData | GlucoseRoundedData)[] => {
    if (!dataPatientData) return []
    return dataPatientData.filter(isGlucoseSeriesPoint)
  }, [dataPatientData])

  const last10PatientData = useMemo((): (GlucoseData | GlucoseRoundedData)[] => {
    if (!lastPatientData.length) return []
    return [...lastPatientData]
      .sort((a, b) => glucosePointTime(b) - glucosePointTime(a))
      .slice(0, 10)
  }, [lastPatientData])

  const handleGlucoseKindChange = (e: ChangeEvent<HTMLSelectElement>) => {
    setGlucoseDataKind(e.target.value as GlucoseDataFilterCode)
  }

  const sortedChartData = [...lastPatientData].sort(
    (a, b) => glucosePointTime(a) - glucosePointTime(b),
  )

  return (
    <div className="p-4">
      <DateRangeFilterCard
        idPrefix="glucose-data"
        ariaLabel="Filtros por rango de fechas — glucosa"
        startValue={toDatetimeLocalValue(new Date(startDate))}
        endValue={toDatetimeLocalValue(new Date(endDate))}
        onStartChange={handleStartDateChange}
        onEndChange={handleEndDateChange}
        extraControls={
          <>
            <label
              htmlFor="glucose-data-type-select"
              className="block text-sm font-medium text-gray-700"
            >
              Tipo de glucosa
            </label>
            <select
              id="glucose-data-type-select"
              value={glucoseDataKind}
              onChange={handleGlucoseKindChange}
              className="mt-1.5 block w-full rounded-xl border border-gray-200 bg-gray-50/80 px-3 py-2.5 text-sm text-gray-900 shadow-inner transition focus:border-teal-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/20"
            >
              {GLUCOSE_DATA_FILTER_OPTIONS.map((opt) => (
                <option key={opt.code} value={opt.code}>
                  {opt.name}
                </option>
              ))}
            </select>
          </>
        }
      />
      <div className="flex flex-col items-center">
        <h2 className="mb-4 text-xl font-bold">Datos de glucosa</h2>
        <StudyPatientCard studyId={study} patientId={patient} />
        <div className="w-1/4">
          <div className="rounded-lg bg-gray-100 p-4 px-16 text-center shadow-lg">
            {(!patient || !study) && (
              <div className="text-gray-500">
                Selecciona un paciente y un estudio para ver los datos
              </div>
            )}
            {isLoadingPatientData && <div>Cargando...</div>}
            {(isErrorPatientData || !last10PatientData) && (
              <div>Error al cargar los datos</div>
            )}
            {last10PatientData && (
              <DateDataListCard
                dataItems={last10PatientData.map((data) => ({
                  id: data.id,
                  date: glucosePointTime(data),
                  // TFM (US #2): las lecturas antiguas no tienen unidad guardada.
                  data: `${data.glucose_value} ${data.unit ?? '(sin unidad)'}`,
                }))}
              />
            )}
          </div>
        </div>
      </div>

      <div className="flex flex-col items-center">
        <LineChart
          xAxis={[
            {
              tickLabelInterval: () => true,
              tickLabelStyle: { angle: -45 },
              label: 'Fecha',
              position: 'bottom',
              data: sortedChartData.map((data) => glucosePointTime(data)),
              height: 100,
              valueFormatter: formatChartAxisTimestamp,
            },
          ]}
          series={[
            {
              data: sortedChartData.map((data) => data.glucose_value),
            },
          ]}
          height={400}
          width={800}
          colors={['teal']}
          title="Glucosa"
          yAxis={[{ label: 'mg/dL' }]}
        />
      </div>
    </div>
  )
}
