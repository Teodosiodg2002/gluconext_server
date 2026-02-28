import { PatientsStudySchema } from "@/types/Patient";
import api from "@/lib/axios";


export async function getDoctorPatients(getToken: () => string | undefined) {
  try {
    const token = getToken();
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    const { data } = await api.get("/my-patients");

    const result = PatientsStudySchema.safeParse(data);
    if(result.success) {
        return result.data;
    } else{
      throw new Error("Failed to fetch doctor patients");
    }
    
  } catch (error){
    throw new Error("Failed to fetch doctor patients");
  }
}