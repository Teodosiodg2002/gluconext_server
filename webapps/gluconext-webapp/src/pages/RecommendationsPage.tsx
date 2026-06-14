import DateDataListCard from '@/components/DateDataListCard'
import { DateRangeFilterCard } from '@/components/DateRangeFilterCard'
import StudyPatientCard from '@/components/StudyPatientCard'
import useDateRangeFilter from '@/hooks/useDateRangeFilter'
import useRecommendations from '@/hooks/useRecommendations'
import { defaultPageRangeISO, toDatetimeLocalValue } from '@/utils/dateRange'
import { useMemo } from 'react'
import { useParams } from 'react-router-dom'

export const RecommendationsPage = () => {
  const study = useParams().study
  const patient = useParams().patient

  const { startDate, endDate, handleStartDateChange, handleEndDateChange } =
    useDateRangeFilter(defaultPageRangeISO)

  const {
    data: recommendationsData,
    isLoading: isLoadingRecommendationsData,
    isError: isErrorRecommendationsData,
  } = useRecommendations(patient ?? '', study ?? '', startDate, endDate)

  const last10Recommendations = useMemo(() => {
    if (!recommendationsData?.length) return []
    return [...recommendationsData]
      .sort((a, b) => b.created_at - a.created_at)
      .slice(0, 10)
  }, [recommendationsData])

  return (
    <div className="p-4">
      <DateRangeFilterCard
        idPrefix="recommendations"
        ariaLabel="Filtros por rango de fechas — recomendaciones"
        startValue={toDatetimeLocalValue(new Date(startDate))}
        endValue={toDatetimeLocalValue(new Date(endDate))}
        onStartChange={handleStartDateChange}
        onEndChange={handleEndDateChange}
      />
      <div className="flex flex-col items-center">
        <h2 className="mb-4 text-xl font-bold">Recomendaciones</h2>
        <StudyPatientCard studyId={study} patientId={patient} />
        <div className="w-3/5">
          <div className="rounded-lg bg-gray-100 p-4 px-16 text-center shadow-lg">
            {(!patient || !study) && (
              <div className="text-gray-500">
                Selecciona un paciente y un estudio para ver los datos
              </div>
            )}
            {isLoadingRecommendationsData && <div>Cargando...</div>}
            {(isErrorRecommendationsData || !last10Recommendations) && (
              <div>Error al cargar los datos</div>
            )}
            {last10Recommendations && (
              <DateDataListCard
                dataItems={last10Recommendations.map((data) => ({
                  id: data.id,
                  date: data.created_at,
                  data: data.recommendation_text,
                }))}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
