import { z } from "zod";

export const RecommendationSchema = z.object({
    id: z.uuid(),
    study_id: z.uuid(),
    patient_id: z.uuid(),
    // TFM (US #7, tarea #12): la predicción de la que sale.
    analytic_id: z.uuid().nullish(),
    predicted_value: z.number(),
    recommendation_text: z.string(),
    created_at: z.number(),
});

export const ListRecommendationSchema = z.array(RecommendationSchema);

export const RecommendationResponseSchema = z.object({
    recommendations: z.array(RecommendationSchema),
});

export type Recommendation = z.infer<typeof RecommendationSchema>;