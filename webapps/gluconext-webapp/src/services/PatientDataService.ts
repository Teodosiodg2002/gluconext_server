import api from "@/lib/axios";
import { GlucoseSchema } from "@/types/Glucose";

export async function getPatientData(token: string | undefined, patientId: string, studyId: string, startDate: string, endDate: string) {
    try {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        const body = {
            userId: patientId,
            studyId: studyId,
            startDate: startDate,
            endDate: endDate,
        }
        const { data } = await api.post('/data/search', body);
        const result = GlucoseSchema.array().safeParse(data);
        if(result.success) {
            return result.data;
        } else {
            throw new Error("Failed to parse patient data");
        }
    } catch (error) {
        throw new Error("Failed to fetch patient data");
    }
}