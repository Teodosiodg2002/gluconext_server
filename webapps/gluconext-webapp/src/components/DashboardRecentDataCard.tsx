import { DataTypes } from '@/types/DataTypes'
import type { DashboardRecentRow } from '@/utils/dashboardData'
import { formatLocaleDate } from '@/utils/formatDate'

type DashboardRecentDataCardProps = {
  hasSelection: boolean
  isLoading: boolean
  isError: boolean
  rows: DashboardRecentRow[]
  hasFetchedData: boolean
}

export function DashboardRecentDataCard({
  hasSelection,
  isLoading,
  isError,
  rows,
  hasFetchedData,
}: DashboardRecentDataCardProps) {
  return (
    <div className="flex flex-col items-center">
      <h2 className="mb-4 text-xl font-bold">Últimos datos</h2>
      <div className="w-2/5">
        <div className="rounded-lg bg-gray-100 p-4 px-16 shadow-lg">
          {!hasSelection && (
            <div className="text-gray-500">
              Selecciona un paciente y un estudio para ver los datos
            </div>
          )}
          {isLoading && <div>Cargando...</div>}
          {isError && <div>Error al cargar los datos</div>}
          {rows.length > 0 && (
            <div>
              {rows.map((data) => (
                <div key={data.id} className="flex flex-row items-center gap-4">
                  <div className="text-sm text-gray-500">
                    {formatLocaleDate(data.measuredAt)}
                  </div>
                  <div className="text-sm text-gray-800">
                    {data.source === DataTypes.GLUCOSE && (
                      <>
                        <i className="bi bi-droplet-fill" /> {data.glucoseValue}{' '}
                        mg/dL
                      </>
                    )}
                    {data.source === DataTypes.STEP && (
                      <>
                        <i className="bi bi-person-walking" /> {data.stepCount}{' '}
                        pasos
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
          {hasSelection && hasFetchedData && rows.length === 0 && (
            <div className="text-gray-500">
              No hay datos en el período seleccionado
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
