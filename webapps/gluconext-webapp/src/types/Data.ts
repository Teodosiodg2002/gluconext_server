import { z } from "zod";


export const DataSchema = z.object({
    id: z.string(),
    studyId: z.string(),
    patientId: z.string(),
    measuredAt: z.number(),
});

export const GlucoseSchema = DataSchema.extend({
    glucoseValue: z.number()
});

export const StepSchema = DataSchema.extend({
    stepCount: z.number(),
});

export const ComposedDataSchema = z.object({
    data: z.object({
        glucose: z.array(GlucoseSchema).default([]),
        step: z.array(StepSchema).default([]),
    }),
}); 

export type UnifiedRow =
  | { source: "glucose"; id: string; measuredAt: number; glucoseValue: number }
  | { source: "step"; id: string; measuredAt: number; stepCount: number };


export type GlucoseData = z.infer<typeof GlucoseSchema>;
export type StepData = z.infer<typeof StepSchema>;

export type ComposedData = z.infer<typeof ComposedDataSchema>;