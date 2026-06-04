import { describe, expect, it } from 'vitest'
import {
  PatientSchema,
  PatientsStudySchema,
  PatientStudySchema,
  StudySchema,
} from '@/types/StudyPatient'

const validPatient = {
  id: 'patient-1',
  name: 'Ana',
  lastName: 'García',
  userName: 'ana.garcia',
  email: 'ana@example.com',
}

const validStudy = { id: 'study-1', name: 'Estudio piloto' }

describe('StudyPatient schemas', () => {
  it('acepta paciente y estudio', () => {
    expect(PatientSchema.safeParse(validPatient).success).toBe(true)
    expect(StudySchema.safeParse(validStudy).success).toBe(true)
  })

  it('acepta relación paciente-estudio', () => {
    const row = {
      id: 'ps-1',
      patient: validPatient,
      study: validStudy,
    }
    expect(PatientStudySchema.safeParse(row).success).toBe(true)
  })

  it('parsea lista de pacientes del doctor', () => {
    const list = [
      {
        id: 'ps-1',
        patient: validPatient,
        study: validStudy,
      },
    ]
    expect(PatientsStudySchema.safeParse(list).success).toBe(true)
  })

  it('rechaza paciente sin email', () => {
    const { email: _email, ...incomplete } = validPatient
    expect(PatientSchema.safeParse(incomplete).success).toBe(false)
  })
})
