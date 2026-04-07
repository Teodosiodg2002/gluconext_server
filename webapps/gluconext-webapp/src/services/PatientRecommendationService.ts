import api from "@/lib/axios";
import { ListRecommendationSchema } from "@/types/Recommendation";

export async function getRecommendations(token: string | undefined, patientId: string, studyId: string, startDate: string, endDate: string) {
    try {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        const body = {
            patientId: patientId,
            studyId: studyId,
            startDate: startDate,
            endDate: endDate,
        }
        const { data } = await api.post('recommendations-queries', body);
        const result = ListRecommendationSchema.safeParse(data);
        if(result.success) {
            return result.data;
        } else {
            throw new Error("Failed to parse recommendations data");
        }
    } catch (error) {
        throw new Error("Failed to fetch recommendations data");
    }
}