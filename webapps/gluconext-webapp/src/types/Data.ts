import { z } from "zod";


export const DataSchema = z.object({
    id: z.uuid(),
    study_id: z.uuid(),
    patient_id: z.uuid(),
    unit: z.string(),
    measured_at: z.number(),
    data_type: z.string(),
});

export const GlucoseSchema = DataSchema.extend({
    data_type: z.literal("glucose"),
    glucose_value: z.number(),
    // TFM (US #2): null en las lecturas guardadas antes de la US #2 (la unidad no se inventa).
    unit: z.string().nullable(),
});

export const StepSchema = DataSchema.extend({
    data_type: z.literal("step"),
    step_count: z.number(),
});

export const GlucoseRoundedSchema = DataSchema.extend({
    data_type: z.literal("glucose_rounded"),
    glucose_value: z.number(),
    measured_at_rounded: z.number(),
});

export const DataPointSchema = z.discriminatedUnion(
    "data_type", 
    [
        GlucoseSchema, 
        StepSchema,
        GlucoseRoundedSchema
    ]
);

export const DataArraySchema = z.array(DataPointSchema);


export type Data = z.infer<typeof DataSchema>;
export type GlucoseData = z.infer<typeof GlucoseSchema>;
export type StepData = z.infer<typeof StepSchema>;
export type GlucoseRoundedData = z.infer<typeof GlucoseRoundedSchema>;

export type DataPoint = z.infer<typeof DataPointSchema>;
export type DataArray = z.infer<typeof DataArraySchema>;