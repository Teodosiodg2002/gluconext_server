import { useMutation, useQuery } from "@tanstack/react-query";
import patientsDoctorApi from "@Utils/api/patientsDoctorApi";

interface Doctor {
  id: string;
  name: string;
}

interface DoctorError {
  message: string;
}

/** Identificadores enviados al backend: emails (reclutamiento por correo) o usernames/ids de Keycloak (anónimos desde el CSV). */
export interface AssignPatientDoctorPayload {
  patientIds: string[];
  doctorId: string;
  studyId: string;
  studyName: string;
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
    mutationFn: async (input: AssignPatientDoctorPayload) => {
      const { data } = await patientsDoctorApi.post('/api/patient-doctor/patient-doctor', input);
      return data;
    },
  });
};
