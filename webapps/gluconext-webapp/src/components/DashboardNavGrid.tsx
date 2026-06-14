type DashboardNavItem = {
  title: string
  description: string
  path: string
}

const DASHBOARD_NAV_ITEMS: DashboardNavItem[] = [
  {
    title: 'Resumen de Glucosa',
    description: 'Últimos datos de glucosa registrados.',
    path: 'glucose-data',
  },
  {
    title: 'Resumen de Actividad Física',
    description: 'Últimos datos de actividad física registrados.',
    path: 'step-data',
  },
  {
    title: 'Analíticas Recientes',
    description: 'Analíticas recientes.',
    path: 'analytics',
  },
  {
    title: 'Recomendaciones Recientes',
    description: 'Recomendaciones basadas en los últimos datos.',
    path: 'recommendations',
  },
]

type DashboardNavGridProps = {
  onNavigate: (path: string) => void
}

export function DashboardNavGrid({ onNavigate }: DashboardNavGridProps) {
  return (
    <div className="mt-6 grid grid-cols-2 gap-4">
      {DASHBOARD_NAV_ITEMS.map((item) => (
        <button
          key={item.path}
          type="button"
          onClick={() => onNavigate(item.path)}
          className="cursor-pointer rounded-lg bg-teal-700 px-6 py-10 text-center hover:bg-teal-900"
        >
          <h2 className="text-lg font-semibold text-white">{item.title}</h2>
          <p className="text-white">{item.description}</p>
        </button>
      ))}
    </div>
  )
}
