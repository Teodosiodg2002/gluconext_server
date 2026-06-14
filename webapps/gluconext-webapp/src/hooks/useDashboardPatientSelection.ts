import useDoctorPatients from '@/hooks/useDoctorPatients'
import { usePatientStore } from '@/stores/patientStore'
import {
  dedupePatientStudiesByPatient,
  studiesForPatient,
} from '@/utils/dashboardData'
import { useMemo } from 'react'

export default function useDashboardPatientSelection() {
  const {
    data: dataPatients,
    isLoading: isLoadingPatients,
    isError: isErrorPatients,
  } = useDoctorPatients()

  const {
    selectedPatient,
    selectedStudy,
    setPatient,
    setStudy,
    resetPatient,
    resetStudy,
  } = usePatientStore()

  const uniquePatients = useMemo(
    () => (dataPatients ? dedupePatientStudiesByPatient(dataPatients) : []),
    [dataPatients],
  )

  const studies = useMemo(
    () => studiesForPatient(dataPatients, selectedPatient?.id),
    [dataPatients, selectedPatient],
  )

  const selectPatient = (patientId: string) => {
    const patientStudy = uniquePatients.find(
      (entry) => entry.patient.id === patientId,
    )

    if (patientStudy) {
      setPatient(patientStudy.patient)
      setStudy(patientStudy.study.id)
      return
    }

    resetPatient()
    resetStudy()
  }

  const selectStudy = (studyId: string) => {
    setStudy(studyId)
  }

  return {
    dataPatients,
    isLoadingPatients,
    isErrorPatients,
    uniquePatients,
    studies,
    selectedPatient,
    selectedStudy,
    selectPatient,
    selectStudy,
  }
}
