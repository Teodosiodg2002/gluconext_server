import { useAuth } from "@/provider/AuthProvider";
import { getAnalytics } from "@/services/PatientAnalyticsService";
import type { AnalyticsComposedData } from "@/types/Analytics";
import { useQuery } from "@tanstack/react-query";

const useAnalytics = (patientId: string, studyId: string, startDate: string, endDate: string) => {
    const { getToken } = useAuth();
    
    return useQuery<AnalyticsComposedData, Error>({
        queryKey: ['analytics', patientId, studyId, startDate, endDate],
        queryFn: () => getAnalytics(getToken(), patientId, studyId, startDate, endDate),
        enabled: !!patientId && !!studyId
    })
}

export default useAnalytics;