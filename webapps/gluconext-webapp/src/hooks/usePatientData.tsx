import { useAuth } from "@/auth/infrastructure/react/AuthProvider";
import { getPatientData } from "@/services/PatientDataService";
import type { ComposedData } from "@/types/Data";
import { useQuery } from "@tanstack/react-query";

const usePatientData = (patientId: string, studyId: string, startDate: string, endDate: string) => {
    const { getToken } = useAuth();
    
    return useQuery<ComposedData, Error>({
        queryKey: ['patient-data', patientId, studyId, startDate, endDate],
        queryFn: () => getPatientData(getToken(), patientId, studyId, startDate, endDate),
        enabled: !!patientId && !!studyId
    })
}

export default usePatientData;