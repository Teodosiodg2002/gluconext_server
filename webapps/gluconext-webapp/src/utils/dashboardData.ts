import { DataTypes } from '@/types/DataTypes'
import type { DataArray } from '@/types/Data'
import type { PatientStudy, Study } from '@/types/StudyPatient'

export function studiesForPatient(
  patientStudies: PatientStudy[] | undefined,
  patientId: string | undefined,
): Study[] {
  if (!patientStudies || !patientId) return []
  return patientStudies
    .filter((patientStudy) => patientStudy.patient.id === patientId)
    .map((patientStudy) => patientStudy.study)
}

export type DashboardRecentRow =
  | {
      source: typeof DataTypes.GLUCOSE
      id: string
      measuredAt: number
      glucoseValue: number
    }
  | {
      source: typeof DataTypes.STEP
      id: string
      measuredAt: number
      stepCount: number
    }

export function buildDashboardRecentRows(
  data: DataArray | undefined,
  limit = 10
): DashboardRecentRow[] {
  if (!data?.length) return []

  const rows: DashboardRecentRow[] = []
  for (const p of data) {
    if (p.data_type === 'glucose') {
      rows.push({
        source: DataTypes.GLUCOSE,
        id: p.id,
        measuredAt: p.measured_at,
        glucoseValue: p.glucose_value,
      })
    } else if (p.data_type === 'step') {
      rows.push({
        source: DataTypes.STEP,
        id: p.id,
        measuredAt: p.measured_at,
        stepCount: p.step_count,
      })
    }
  }

  return rows.sort((a, b) => b.measuredAt - a.measuredAt).slice(0, limit)
}

/** Un paciente por id aunque aparezca en varios estudios. */
export function dedupePatientStudiesByPatient(
  patientStudies: PatientStudy[]
): PatientStudy[] {
  return [...new Map(patientStudies.map((ps) => [ps.patient.id, ps])).values()]
}
