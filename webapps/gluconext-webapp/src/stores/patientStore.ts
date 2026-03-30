import type { Patient } from '@/types/StudyPatient';
import { create } from 'zustand';

type PatientState = {
    selectedPatient: Patient | null,
    selectedStudy: string,
    setPatient: (data: Patient) => void,
    resetPatient: () => void,
    setStudy: (data: string) => void,
    resetStudy: () => void,
}

export const usePatientStore = create<PatientState>()((set) => ({
    selectedPatient: null,
    selectedStudy: "",

    setPatient: (data) => set({ selectedPatient: data }),
    resetPatient: () => set({ selectedPatient: null }),
    setStudy: (data: string) => set({ selectedStudy: data }),
    resetStudy: () => set({ selectedStudy: "" }),
}))
