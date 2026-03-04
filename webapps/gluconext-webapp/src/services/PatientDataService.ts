import api from "@/lib/axios";
import { ComposedDataSchema } from "@/types/Data";

export async function getPatientData(token: string | undefined, patientId: string, studyId: string, startDate: string, endDate: string) {
    try {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        const body = {
            patientId: patientId,
            studyId: studyId,
            startDate: startDate,
            endDate: endDate,
            includeGlucose: true,
            includeActivity: true,
            includeSleep: true
        }
        const { data } = await api.post('/data/search', body);
        const result = ComposedDataSchema.safeParse(data);
        if(result.success) {
            return result.data;
        } else {
            throw new Error("Failed to parse patient data");
        }
    } catch (error) {
        throw new Error("Failed to fetch patient data");
    }
}