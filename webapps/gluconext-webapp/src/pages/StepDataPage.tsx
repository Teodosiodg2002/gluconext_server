import { DateRangeFilterCard } from '@/components/DateRangeFilterCard'
import DateDataListCard from '@/components/DateDataListCard'
import StudyPatientCard from '@/components/StudyPatientCard'
import useDateRangeFilter from '@/hooks/useDateRangeFilter'
import usePatientData from '@/hooks/usePatientData'
import type { DataPoint, StepData } from '@/types/Data'
import { formatChartAxisTimestamp } from '@/utils/chartAxisValueFormatter'
import { defaultPageRangeISO, toDatetimeLocalValue } from '@/utils/dateRange'
import { LineChart } from '@mui/x-charts'
import { useMemo } from 'react'
import { useParams } from 'react-router-dom'

function isStepPoint(p: DataPoint): p is StepData {
  return p.data_type === 'step'
}

export const StepDataPage = () => {
  const study = useParams().study
  const patient = useParams().patient

  const { startDate, endDate, handleStartDateChange, handleEndDateChange } =
    useDateRangeFilter(defaultPageRangeISO)

  const {
    data: dataPatientData,
    isLoading: isLoadingPatientData,
    isError: isErrorPatientData,
  } = usePatientData(patient ?? '', study ?? '', startDate, endDate, ['step'])

  const lastPatientData = useMemo((): StepData[] => {
    if (!dataPatientData) return []
    return dataPatientData.filter(isStepPoint)
  }, [dataPatientData])

  const last10PatientData = useMemo((): StepData[] => {
    if (!lastPatientData.length) return []
    return [...lastPatientData]
      .sort((a, b) => b.measured_at - a.measured_at)
      .slice(0, 10)
  }, [lastPatientData])

  const sortedChartData = [...lastPatientData].sort(
    (a, b) => a.measured_at - b.measured_at,
  )

  return (
    <div className="p-4">
      <DateRangeFilterCard
        idPrefix="step-data"
        ariaLabel="Filtros por rango de fechas — pasos"
        startValue={toDatetimeLocalValue(new Date(startDate))}
        endValue={toDatetimeLocalValue(new Date(endDate))}
        onStartChange={handleStartDateChange}
        onEndChange={handleEndDateChange}
      />
      <div className="flex flex-col items-center">
        <h2 className="mb-4 text-xl font-bold">Datos de pasos</h2>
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
                  date: data.measured_at,
                  data: data.step_count.toString().concat(' ').concat(data.unit),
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
              data: sortedChartData.map((data) => data.measured_at),
              height: 100,
              valueFormatter: formatChartAxisTimestamp,
            },
          ]}
          series={[
            {
              data: sortedChartData.map((data) => data.step_count),
            },
          ]}
          height={400}
          width={800}
          colors={['teal']}
          title="Pasos"
          yAxis={[{ label: 'Pasos' }]}
        />
      </div>
    </div>
  )
}
