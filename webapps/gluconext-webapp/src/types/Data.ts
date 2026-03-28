import { z } from "zod";


export const DataSchema = z.object({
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
        glucose: z.array(GlucoseSchema),
        step: z.array(StepSchema),
    }),
}); 

export type UnifiedRow =
  | { source: "glucose"; measuredAt: number; glucoseValue: number }
  | { source: "step"; measuredAt: number; stepCount: number };


export type ComposedData = z.infer<typeof ComposedDataSchema>;