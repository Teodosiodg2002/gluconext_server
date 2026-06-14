import { DashboardNavGrid } from '@/components/DashboardNavGrid'
import { DashboardRecentDataCard } from '@/components/DashboardRecentDataCard'
import { DashboardSelectionCard } from '@/components/DashboardSelectionCard'
import useDashboardPatientSelection from '@/hooks/useDashboardPatientSelection'
import usePatientData from '@/hooks/usePatientData'
import {
  buildDashboardRecentRows,
} from '@/utils/dashboardData'
import { dashboardRecentRangeISO } from '@/utils/dateRange'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'react-toastify'

export const DashboardPage = () => {
  const navigate = useNavigate()

  const {
    dataPatients,
    isLoadingPatients,
    isErrorPatients,
    uniquePatients,
    studies,
    selectedPatient,
    selectedStudy,
    selectPatient,
    selectStudy,
  } = useDashboardPatientSelection()

  const [{ startDate, endDate }] = useState(dashboardRecentRangeISO)

  const {
    data: dataPatientData,
    isLoading: isLoadingPatientData,
    isError: isErrorPatientData,
  } = usePatientData(
    selectedPatient?.id ?? '',
    selectedStudy ?? '',
    startDate,
    endDate,
    ['all'],
  )

  const recentRows = useMemo(
    () => buildDashboardRecentRows(dataPatientData),
    [dataPatientData],
  )

  const hasSelection = Boolean(selectedPatient && selectedStudy)

  const navigateToSection = (path: string) => {
    if (!selectedPatient || !selectedStudy) {
      toast.error('Selecciona un paciente y un estudio para ver los datos')
      return
    }

    navigate(`/${path}/${selectedStudy}/${selectedPatient.id}`)
  }

  return (
    <div className="p-4">
      {isLoadingPatients && <div>Cargando...</div>}
      {isErrorPatients && <div>Error al cargar los datos</div>}
      {dataPatients && (
        <DashboardSelectionCard
          uniquePatients={uniquePatients}
          selectedPatient={selectedPatient}
          onSelectPatient={selectPatient}
          studies={studies}
          selectedStudy={selectedStudy}
          onSelectStudy={selectStudy}
        />
      )}

      <DashboardRecentDataCard
        hasSelection={hasSelection}
        isLoading={isLoadingPatientData}
        isError={isErrorPatientData}
        rows={recentRows}
        hasFetchedData={Boolean(dataPatientData)}
      />

      <DashboardNavGrid onNavigate={navigateToSection} />
    </div>
  )
}
