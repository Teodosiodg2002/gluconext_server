import { useMutation, useQuery } from "@tanstack/react-query";
import bffApi from "@Utils/api/bffApi";

interface Doctor {
  id: string;
  name: string;
}

interface DoctorError {
  message: string;
}

/** UUID de usuario Keycloak (paciente en path, doctor en body). */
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
      const { data } = await bffApi.get<Doctor[]>('/api/doctors');
      return Array.isArray(data) ? data : [];
    },
  });
};

export const useCreatePatientDoctor = () => {
  return useMutation({
    mutationFn: async (input: AssignPatientDoctorPayload) => {
      const body = {
        doctorId: input.doctorId,
        studyId: input.studyId,
        studyName: input.studyName,
      };
      await Promise.all(
        input.patientIds.map((patientId) =>
          bffApi.post(`/api/patients/${patientId}/doctors`, body),
        ),
      );
    },
  });
};
