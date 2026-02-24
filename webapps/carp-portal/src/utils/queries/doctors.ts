import { useMutation, useQuery } from "@tanstack/react-query";
import patientsDoctorApi from "@Utils/api/patientsDoctorApi";

interface Doctor {
  id: string;
  name: string;
}

interface DoctorError {
  message: string;
}

interface PatientDoctor {
  patientIds: string[];
  doctorId: string;
  studyId: string;
}

export const useDoctors = () => {
  return useQuery<Doctor[], DoctorError>({
    queryKey: ['doctors'],
    queryFn: async () => {
      const { data } = await patientsDoctorApi.get<Doctor[]>('/api/patient-doctor/doctors');
      return Array.isArray(data) ? data : [];
    },
  });
};

export const useCreatePatientDoctor = () => {
  return useMutation({
    mutationFn: async (input: PatientDoctor) => {
      const { data } = await patientsDoctorApi.post('/api/patient-doctor/patient-doctor', input);
      return data;
    },
  });
};