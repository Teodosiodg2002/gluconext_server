import type { DateRangeISO } from '@/utils/dateRange'
import { useState, type ChangeEvent } from 'react'
import { toast } from 'react-toastify'

export default function useDateRangeFilter(getDefaultRange: () => DateRangeISO) {
  const [{ startDate, endDate }, setDateRange] = useState(getDefaultRange)

  const handleStartDateChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.value === '') {
      setDateRange((range) => ({
        ...range,
        startDate: getDefaultRange().startDate,
      }))
      return
    }
    if (new Date(e.target.value) > new Date(endDate)) {
      toast.error('La fecha de inicio no puede ser mayor que la fecha de fin')
      return
    }
    setDateRange((range) => ({
      ...range,
      startDate: new Date(e.target.value).toISOString(),
    }))
  }

  const handleEndDateChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.value === '') {
      setDateRange((range) => ({
        ...range,
        endDate: getDefaultRange().endDate,
      }))
      return
    }
    if (new Date(e.target.value) < new Date(startDate)) {
      toast.error('La fecha de fin no puede ser menor que la fecha de inicio')
      return
    }
    setDateRange((range) => ({
      ...range,
      endDate: new Date(e.target.value).toISOString(),
    }))
  }

  return { startDate, endDate, handleStartDateChange, handleEndDateChange }
}
