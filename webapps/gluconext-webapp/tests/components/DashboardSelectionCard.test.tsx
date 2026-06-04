import { describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { DashboardSelectionCard } from '@/components/DashboardSelectionCard'
import { doctorPatientsFixture, STUDY_ID } from '@tests/msw/handlers'

const ana = doctorPatientsFixture[0].patient
const estudioA = doctorPatientsFixture[0].study

describe('DashboardSelectionCard', () => {
  const defaultProps = {
    uniquePatients: [{ patient: ana }],
    selectedPatient: null as typeof ana | null,
    onSelectPatient: vi.fn(),
    studies: [estudioA],
    selectedStudy: '',
    onSelectStudy: vi.fn(),
  }

  it('muestra la sección de paciente y estudio', () => {
    render(<DashboardSelectionCard {...defaultProps} />)

    expect(
      screen.getByRole('region', { name: /selección de paciente y estudio/i })
    ).toBeInTheDocument()
    expect(screen.getByLabelText(/^paciente$/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/^estudio$/i)).toBeInTheDocument()
  })

  it('indica carga de pacientes', () => {
    render(<DashboardSelectionCard {...defaultProps} isLoadingPatients />)

    expect(screen.getByText(/cargando pacientes/i)).toBeInTheDocument()
  })

  it('filtra y selecciona un paciente al elegir de la lista', async () => {
    const user = userEvent.setup()
    const onSelectPatient = vi.fn()

    render(
      <DashboardSelectionCard
        {...defaultProps}
        onSelectPatient={onSelectPatient}
      />
    )

    await user.type(screen.getByLabelText(/^paciente$/i), 'Ana')
    const option = await screen.findByRole('button', { name: /Ana García/i })
    await user.click(option)

    expect(onSelectPatient).toHaveBeenCalledWith(ana.id)
  })

  it('muestra sin coincidencias cuando el filtro no encaja', async () => {
    const user = userEvent.setup()

    render(<DashboardSelectionCard {...defaultProps} />)

    await user.type(screen.getByLabelText(/^paciente$/i), 'zzz')

    expect(await screen.findByText(/no hay coincidencias/i)).toBeInTheDocument()
  })

  it('notifica al cambiar el estudio', async () => {
    const user = userEvent.setup()
    const onSelectStudy = vi.fn()

    render(
      <DashboardSelectionCard
        {...defaultProps}
        selectedStudy={STUDY_ID}
        onSelectStudy={onSelectStudy}
      />
    )

    await user.selectOptions(screen.getByLabelText(/^estudio$/i), STUDY_ID)

    expect(onSelectStudy).toHaveBeenCalledWith(STUDY_ID)
  })
})
