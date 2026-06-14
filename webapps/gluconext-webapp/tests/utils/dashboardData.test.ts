import { describe, expect, it } from 'vitest'
import { DataTypes } from '@/types/DataTypes'
import { PATIENT_ID, STUDY_ID, baseDataFields } from '@tests/fixtures'
import {
  buildDashboardRecentRows,
  dedupePatientStudiesByPatient,
  studiesForPatient,
} from '@/utils/dashboardData'

describe('buildDashboardRecentRows', () => {
  it('devuelve vacío sin datos', () => {
    expect(buildDashboardRecentRows(undefined)).toEqual([])
    expect(buildDashboardRecentRows([])).toEqual([])
  })

  it('mapea glucosa y pasos ignorando glucosa redondeada', () => {
    const rows = buildDashboardRecentRows([
      {
        ...baseDataFields,
        data_type: 'glucose',
        glucose_value: 120,
      },
      {
        ...baseDataFields,
        id: '44444444-4444-4444-8444-444444444444',
        data_type: 'step',
        step_count: 800,
        measured_at: 1_700_000_100_000,
      },
      {
        ...baseDataFields,
        id: '55555555-5555-4555-8555-555555555555',
        data_type: 'glucose_rounded',
        glucose_value: 119,
        measured_at_rounded: 1_700_000_200_000,
      },
    ])

    expect(rows).toHaveLength(2)
    expect(rows[0]).toMatchObject({
      source: DataTypes.STEP,
      stepCount: 800,
      measuredAt: 1_700_000_100_000,
    })
    expect(rows[1]).toMatchObject({
      source: DataTypes.GLUCOSE,
      glucoseValue: 120,
    })
  })

  it('ordena por fecha descendente y limita a 10', () => {
    const data = Array.from({ length: 12 }, (_, i) => ({
      ...baseDataFields,
      id: `aaaaaaaa-aaaa-4aaa-8aaa-${String(i).padStart(12, '0')}`,
      data_type: 'glucose' as const,
      glucose_value: 100 + i,
      measured_at: 1_700_000_000_000 + i * 1000,
    }))

    const rows = buildDashboardRecentRows(data, 10)
    expect(rows).toHaveLength(10)
    expect(rows[0].measuredAt).toBeGreaterThan(rows[9].measuredAt)
  })
})

describe('studiesForPatient', () => {
  it('devuelve los estudios del paciente indicado', () => {
    const patient = {
      id: PATIENT_ID,
      name: 'Ana',
      lastName: 'García',
      userName: 'ana',
      email: 'a@b.com',
    }
    const patientStudies = [
      { id: 'ps-1', patient, study: { id: STUDY_ID, name: 'A' } },
      { id: 'ps-2', patient, study: { id: 'study-2', name: 'B' } },
    ]

    expect(studiesForPatient(patientStudies, PATIENT_ID)).toEqual([
      { id: STUDY_ID, name: 'A' },
      { id: 'study-2', name: 'B' },
    ])
    expect(studiesForPatient(patientStudies, undefined)).toEqual([])
    expect(studiesForPatient(undefined, PATIENT_ID)).toEqual([])
  })
})

describe('dedupePatientStudiesByPatient', () => {
  it('conserva una entrada por paciente', () => {
    const patient = {
      id: PATIENT_ID,
      name: 'Ana',
      lastName: 'García',
      userName: 'ana',
      email: 'a@b.com',
    }
    const list = dedupePatientStudiesByPatient([
      { id: 'ps-1', patient, study: { id: STUDY_ID, name: 'A' } },
      {
        id: 'ps-2',
        patient,
        study: { id: 'study-2', name: 'B' },
      },
    ])

    expect(list).toHaveLength(1)
    expect(list[0].study.name).toBe('B')
  })
})
