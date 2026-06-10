import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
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

export interface UnassignPatientDoctorPayload {
  patientIds: string[];
  doctorId: string;
  studyId: string;
}

const studyDoctorPatientsKey = (studyId: string, doctorId: string) =>
  ['study-doctor-patients', studyId, doctorId] as const;

export const useDoctors = () => {
  return useQuery<Doctor[], DoctorError>({
    queryKey: ['doctors'],
    queryFn: async () => {
      const { data } = await bffApi.get<Doctor[]>('/api/doctors');
      return Array.isArray(data) ? data : [];
    },
  });
};

export const useStudyDoctorAssignments = (studyId: string, doctorId: string) => {
  return useQuery<string[], DoctorError>({
    queryKey: studyDoctorPatientsKey(studyId, doctorId),
    queryFn: async () => {
      const { data } = await bffApi.get<string[]>(
        `/api/studies/${studyId}/doctors/${doctorId}/patients`,
      );
      return Array.isArray(data) ? data : [];
    },
    enabled: Boolean(studyId && doctorId),
  });
};

export const useCreatePatientDoctor = () => {
  const queryClient = useQueryClient();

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
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({
        queryKey: studyDoctorPatientsKey(variables.studyId, variables.doctorId),
      });
    },
  });
};

export const useDeletePatientDoctor = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (input: UnassignPatientDoctorPayload) => {
      const body = {
        doctorId: input.doctorId,
        studyId: input.studyId,
      };
      await Promise.all(
        input.patientIds.map((patientId) =>
          bffApi.delete(`/api/patients/${patientId}/doctors`, { data: body }),
        ),
      );
    },
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({
        queryKey: studyDoctorPatientsKey(variables.studyId, variables.doctorId),
      });
    },
  });
};
