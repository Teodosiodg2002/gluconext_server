import { z } from "zod";

export const RecommendationSchema = z.object({
    id: z.uuid(),
    study_id: z.uuid(),
    patient_id: z.uuid(),
    // TFM (US #7, tareas #12 y #14): las predicciones de las que sale, una o varias.
    analytic_ids: z.array(z.uuid()).default([]),
    predicted_value: z.number(),
    recommendation_text: z.string(),
    created_at: z.number(),
});

export const ListRecommendationSchema = z.array(RecommendationSchema);

export const RecommendationResponseSchema = z.object({
    recommendations: z.array(RecommendationSchema),
});

export type Recommendation = z.infer<typeof RecommendationSchema>;