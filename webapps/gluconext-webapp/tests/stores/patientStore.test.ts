import { beforeEach, describe, expect, it } from 'vitest'
import { usePatientStore } from '@/stores/patientStore'
import type { Patient } from '@/types/StudyPatient'

const samplePatient: Patient = {
  id: 'patient-1',
  name: 'Ana',
  lastName: 'García',
  userName: 'ana.garcia',
  email: 'ana@example.com',
}

describe('usePatientStore', () => {
  beforeEach(() => {
    usePatientStore.setState({
      selectedPatient: null,
      selectedStudy: '',
    })
  })

  it('inicia sin paciente ni estudio seleccionado', () => {
    const state = usePatientStore.getState()
    expect(state.selectedPatient).toBeNull()
    expect(state.selectedStudy).toBe('')
  })

  it('guarda paciente y estudio', () => {
    usePatientStore.getState().setPatient(samplePatient)
    usePatientStore.getState().setStudy('study-42')

    const state = usePatientStore.getState()
    expect(state.selectedPatient).toEqual(samplePatient)
    expect(state.selectedStudy).toBe('study-42')
  })

  it('resetea paciente y estudio por separado', () => {
    usePatientStore.getState().setPatient(samplePatient)
    usePatientStore.getState().setStudy('study-42')

    usePatientStore.getState().resetPatient()
    expect(usePatientStore.getState().selectedPatient).toBeNull()
    expect(usePatientStore.getState().selectedStudy).toBe('study-42')

    usePatientStore.getState().resetStudy()
    expect(usePatientStore.getState().selectedStudy).toBe('')
  })
})
