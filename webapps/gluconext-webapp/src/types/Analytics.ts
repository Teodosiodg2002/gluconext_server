import { z } from "zod";

export const AnalyticsDataSchema = z.object({
    id: z.uuid(),
    study_id: z.uuid(),
    patient_id: z.uuid(),
    predicted_value: z.number(),
    predicted_at: z.number(),
});

export const GlucoseMeanAnalyticsDataSchema = AnalyticsDataSchema.extend({
    analytics_type: z.literal("glucose_mean"),
});

export const GlucoseWeightLinearAnalyticsDataSchema = AnalyticsDataSchema.extend({
    analytics_type: z.literal("glucose_weight_linear"),
});

export const AnalyticsPointSchema = z.discriminatedUnion(
    "analytics_type",
    [
        GlucoseMeanAnalyticsDataSchema,
        GlucoseWeightLinearAnalyticsDataSchema,
    ]
);

export const AnalyticsArraySchema = z.array(AnalyticsPointSchema);
export const AnalyticsResponseSchema = z.object({
    analytics: AnalyticsArraySchema,
});

export type AnalyticsData = z.infer<typeof AnalyticsDataSchema>;
export type GlucoseMeanAnalyticsData = z.infer<typeof GlucoseMeanAnalyticsDataSchema>;
export type GlucoseWeightLinearAnalyticsData = z.infer<typeof GlucoseWeightLinearAnalyticsDataSchema>;
export type AnalyticsPoint = z.infer<typeof AnalyticsPointSchema>;
export type AnalyticsArray = z.infer<typeof AnalyticsArraySchema>;
