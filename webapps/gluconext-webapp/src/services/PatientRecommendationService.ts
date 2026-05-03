import api from "@/lib/axios";
import { RecommendationResponseSchema } from "@/types/Recommendation";

export async function getRecommendations(token: string | undefined, patientId: string, studyId: string, startDate: string, endDate: string) {
    api.defaults.headers.common["Authorization"] = `Bearer ${token}`;
    const body = {
        patientId,
        studyId,
        startDate,
        endDate,
    };
    let data: unknown;
    try {
        ({ data } = await api.post("recommendations-queries", body));
    } catch {
        throw new Error("Failed to fetch recommendations data");
    }
    const result = RecommendationResponseSchema.safeParse(data);
    if (!result.success) {
        console.error("[recommendations-queries] Validación Zod:", result.error.flatten());
        throw new Error("Failed to parse recommendations data");
    }
    return result.data.recommendations;
}