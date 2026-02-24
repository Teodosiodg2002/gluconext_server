import { useQuery } from "@tanstack/react-query";
import patientsDoctorApi from "@Utils/api/patientsDoctorApi";

interface Doctor {
  id: string;
  name: string;
}

interface DoctorError {
  message: string;
}

const useDoctors = () => {
  return useQuery<Doctor[], DoctorError>({
    queryKey: ['doctors'],
    queryFn: async () => {
      const { data } = await patientsDoctorApi.get<Doctor[]>('/api/patient-doctor/doctors');
      return Array.isArray(data) ? data : [];
    },
  });
};

export default useDoctors;