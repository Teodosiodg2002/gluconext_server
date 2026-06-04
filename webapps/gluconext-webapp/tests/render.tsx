import { render, type RenderOptions } from '@testing-library/react'
import { QueryClientProvider } from '@tanstack/react-query'
import type { ReactElement, ReactNode } from 'react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { AppLayout } from '@/layouts/AppLayout'
import { DashboardPage } from '@/pages/DashboardPage'
import { GlucoseDataPage } from '@/pages/GlucoseDataPage'
import { AnalyticsPage } from '@/pages/AnalyticsPage'
import { RecommendationsPage } from '@/pages/RecommendationsPage'
import { StepDataPage } from '@/pages/StepDataPage'
import { PATIENT_ID, STUDY_ID } from '@tests/fixtures'
import { usePatientStore } from '@/stores/patientStore'
import { mockAuthState } from '@tests/mocks/auth'
import { createTestQueryClient } from '@tests/renderHook'

type AuthMockParams = Parameters<typeof mockAuthState>[0]

type RenderWithRouterOptions = {
  route?: string
  auth?: AuthMockParams
} & Omit<RenderOptions, 'wrapper'>

export function renderWithRouter(
  ui: ReactElement,
  { route = '/', auth, ...options }: RenderWithRouterOptions = {}
) {
  mockAuthState(auth)
  return render(<MemoryRouter initialEntries={[route]}>{ui}</MemoryRouter>, options)
}

type RenderAppLayoutOptions = {
  route?: string
  outlet?: ReactNode
  auth?: AuthMockParams
}

export function renderAppLayout({
  route = '/',
  outlet = <div>Contenido de prueba</div>,
  auth,
}: RenderAppLayoutOptions = {}) {
  mockAuthState(auth)
  return render(
    <MemoryRouter initialEntries={[route]}>
      <Routes>
        <Route path="/login" element={<div>Página de login</div>} />
        <Route path="/" element={<AppLayout />}>
          <Route index element={outlet} />
        </Route>
        <Route
          path="/glucose-data/:study/:patient"
          element={<AppLayout />}
        >
          <Route index element={outlet} />
        </Route>
      </Routes>
    </MemoryRouter>
  )
}

export function resetPatientStore() {
  usePatientStore.setState({ selectedPatient: null, selectedStudy: '' })
}

type RenderPageOptions = {
  route?: string
  auth?: AuthMockParams
}

/** Página con React Query, router y auth mock (p. ej. Dashboard). */
export function renderDashboardPage({ route = '/', auth }: RenderPageOptions = {}) {
  mockAuthState(auth)
  resetPatientStore()
  const queryClient = createTestQueryClient()

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[route]}>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route
            path="/glucose-data/:study/:patient"
            element={<div>Página de glucosa</div>}
          />
          <Route
            path="/step-data/:study/:patient"
            element={<div>Página de pasos</div>}
          />
          <Route
            path="/analytics/:study/:patient"
            element={<div>Página de analíticas</div>}
          />
          <Route
            path="/recommendations/:study/:patient"
            element={<div>Página de recomendaciones</div>}
          />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>
  )
}

type RenderGlucosePageOptions = RenderPageOptions & {
  studyId?: string
  patientId?: string
}

export function renderGlucoseDataPage({
  route,
  studyId = STUDY_ID,
  patientId = PATIENT_ID,
  auth,
}: RenderGlucosePageOptions = {}) {
  mockAuthState(auth)
  const queryClient = createTestQueryClient()
  const path =
    route ?? `/glucose-data/${encodeURIComponent(studyId)}/${encodeURIComponent(patientId)}`

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path="/glucose-data/:study/:patient"
            element={<GlucoseDataPage />}
          />
          <Route
            path="/glucose-data-sin-params"
            element={<GlucoseDataPage />}
          />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>
  )
}

type RenderStepPageOptions = RenderPageOptions & {
  studyId?: string
  patientId?: string
}

export function renderStepDataPage({
  route,
  studyId = STUDY_ID,
  patientId = PATIENT_ID,
  auth,
}: RenderStepPageOptions = {}) {
  mockAuthState(auth)
  const queryClient = createTestQueryClient()
  const path =
    route ?? `/step-data/${encodeURIComponent(studyId)}/${encodeURIComponent(patientId)}`

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path="/step-data/:study/:patient"
            element={<StepDataPage />}
          />
          <Route path="/step-data-sin-params" element={<StepDataPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>
  )
}

type RenderAnalyticsPageOptions = RenderPageOptions & {
  studyId?: string
  patientId?: string
}

export function renderAnalyticsPage({
  route,
  studyId = STUDY_ID,
  patientId = PATIENT_ID,
  auth,
}: RenderAnalyticsPageOptions = {}) {
  mockAuthState(auth)
  const queryClient = createTestQueryClient()
  const path =
    route ?? `/analytics/${encodeURIComponent(studyId)}/${encodeURIComponent(patientId)}`

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path="/analytics/:study/:patient"
            element={<AnalyticsPage />}
          />
          <Route path="/analytics-sin-params" element={<AnalyticsPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>
  )
}

type RenderRecommendationsPageOptions = RenderPageOptions & {
  studyId?: string
  patientId?: string
}

export function renderRecommendationsPage({
  route,
  studyId = STUDY_ID,
  patientId = PATIENT_ID,
  auth,
}: RenderRecommendationsPageOptions = {}) {
  mockAuthState(auth)
  const queryClient = createTestQueryClient()
  const path =
    route ??
    `/recommendations/${encodeURIComponent(studyId)}/${encodeURIComponent(patientId)}`

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path="/recommendations/:study/:patient"
            element={<RecommendationsPage />}
          />
          <Route
            path="/recommendations-sin-params"
            element={<RecommendationsPage />}
          />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>
  )
}
