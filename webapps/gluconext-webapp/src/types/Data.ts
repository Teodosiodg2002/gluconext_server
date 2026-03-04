import { z } from "zod";

export const GlucoseSchema = z.object({
    glucoseValue: z.number(),
    studyId: z.string(),
    patientId: z.string(),
    measuredAt: z.number(),
});

export type Glucose = z.infer<typeof GlucoseSchema>;

export const ComposedDataSchema = z.object({
    glucoseData: z.array(GlucoseSchema),
});

export type ComposedData = z.infer<typeof ComposedDataSchema>;