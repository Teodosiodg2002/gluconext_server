import { z } from "zod";

export const RecommendationSchema = z.object({
    id: z.string(),
    study_id: z.string(),
    patient_id: z.string(),
    predicted_value: z.number(),
    recommendation_text: z.string(),
    created_at: z.number(),
});

export const ListRecommendationSchema = z.array(RecommendationSchema);

export type Recommendation = z.infer<typeof RecommendationSchema>;