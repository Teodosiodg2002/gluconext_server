import type { Patient } from '@/types/Patient';
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

type PatientState = {
    selectedPatient: Patient | null,
    selectedStudy: string,
    setPatient: (data: Patient) => void,
    resetPatient: () => void,
    setStudy: (data: string) => void,
    resetStudy: () => void,
}

export const usePatientStore = create<PatientState>()(
    persist((set) => (
    {
    selectedPatient: null,
    selectedStudy: "",
    
    setPatient: (data) => {
        set({ selectedPatient: data })
    },
    resetPatient: () => {
        set({ selectedPatient: null })
    },
    setStudy: (data) => {
        set({ selectedStudy: data })
    },
    resetStudy: () => {
        set({ selectedStudy: "" })
    }}),
    {
        name: 'patient-store',
    }
))
