import { z } from "zod";

export const GlucoseSchema = z.object({
    glucose_value: z.number(),
    study_id: z.string(),
    patient_id: z.string(),
    timestamp: z.string(),
});

export type Glucose = z.infer<typeof GlucoseSchema>;