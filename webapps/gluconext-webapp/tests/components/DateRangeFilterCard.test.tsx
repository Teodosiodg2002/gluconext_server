import { describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { DateRangeFilterCard } from '@/components/DateRangeFilterCard'

describe('DateRangeFilterCard', () => {
  const defaultProps = {
    idPrefix: 'glucose-data',
    ariaLabel: 'Filtros de glucosa',
    startValue: '2025-06-01T08:00',
    endValue: '2025-06-04T18:00',
    onStartChange: vi.fn(),
    onEndChange: vi.fn(),
  }

  it('muestra la sección de filtros y los campos de fecha', () => {
    render(<DateRangeFilterCard {...defaultProps} />)

    expect(screen.getByRole('region', { name: 'Filtros de glucosa' })).toBeInTheDocument()
    expect(screen.getByText('Filtros')).toBeInTheDocument()
    expect(screen.getByLabelText(/fecha y hora de inicio/i)).toHaveAttribute(
      'id',
      'glucose-data-range-start'
    )
    expect(screen.getByLabelText(/fecha y hora de fin/i)).toHaveAttribute(
      'id',
      'glucose-data-range-end'
    )
  })

  it('notifica al cambiar la fecha de fin', () => {
    const onEndChange = vi.fn()

    render(
      <DateRangeFilterCard {...defaultProps} onEndChange={onEndChange} />
    )

    const endInput = screen.getByLabelText(/fecha y hora de fin/i)
    fireEvent.input(endInput, { target: { value: '2025-06-05T12:00' } })

    expect(onEndChange).toHaveBeenCalledTimes(1)
  })

  it('renderiza controles extra cuando se proporcionan', () => {
    render(
      <DateRangeFilterCard
        {...defaultProps}
        extraControls={<label htmlFor="tipo">Tipo de dato</label>}
      />
    )

    expect(screen.getByText('Tipo de dato')).toBeInTheDocument()
  })
})
