import z from "zod";


export const PatientSchema = z.object({
    id: z.string(),
    name: z.string(),
    lastName: z.string(),
    userName: z.string(),
    email: z.string(),
})

export type Patient = z.infer<typeof PatientSchema>;


export const PatientStudySchema = z.object({
    patient: PatientSchema,
    studyId: z.string(),
})

export const PatientsStudySchema = z.array(PatientStudySchema);

export type PatientStudy = z.infer<typeof PatientStudySchema>;