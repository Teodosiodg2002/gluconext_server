import { useQuery } from "@tanstack/react-query";
import type { PatientStudy } from "@/types/Patient";
import { getDoctorPatients } from "../services/DoctorPatientService";
import { useAuth } from "@/auth/infrastructure/react/AuthProvider";


const useDoctorPatients = () => {
    const { getToken } = useAuth();

    return useQuery<PatientStudy[], Error>({
        queryKey: ['doctor-patients'],
        queryFn: () => getDoctorPatients(getToken())
    })
}

export default useDoctorPatients;