import api from "@/lib/axios";
import { AnalyticsComposedDataSchema } from "@/types/Analytics";

export async function getAnalytics(token: string | undefined, patientId: string, studyId: string, startDate: string, endDate: string) {
    try {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        const body = {
            patientId: patientId,
            studyId: studyId,
            startDate: startDate,
            endDate: endDate,
        }
        const { data } = await api.post('/analytics/search', body);
        const result = AnalyticsComposedDataSchema.safeParse(data);
        if(result.success) {
            return result.data;
        } else {
            throw new Error("Failed to parse analytics data");
        }
    } catch (error) {
        throw new Error("Failed to fetch analytics data");
    }
}