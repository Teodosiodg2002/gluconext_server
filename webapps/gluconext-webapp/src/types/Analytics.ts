import { z } from "zod";

export const AnalyticsDataSchema = z.object({
    studyId: z.string(),
    patientId: z.string(),
    predictedValue: z.number(),
    predictedAt: z.number(),
});

export const AnalyticsComposedDataSchema = z.object({
    analyticsData: z.array(AnalyticsDataSchema).default([]),
});

export type AnalyticsComposedData = z.infer<typeof AnalyticsComposedDataSchema>;