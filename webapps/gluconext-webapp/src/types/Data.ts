import { z } from "zod";

export const GlucoseSchema = z.object({
    patientId: z.string(),
    studyId: z.string(),
    glucoseValue: z.number(),
    timestamp: z.union([z.number(), z.string()]),
});

export type Glucose = z.infer<typeof GlucoseSchema>;

export const ComposedDataSchema = z.object({
    glucoseData: z.array(GlucoseSchema),
});

export type ComposedData = z.infer<typeof ComposedDataSchema>;