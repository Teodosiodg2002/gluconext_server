import useDoctorPatients from "@/hooks/useDoctorPatients";
import { usePatientStore } from "@/stores/patientStore";
import { useState } from "react";
import { Navigate } from "react-router-dom";

export const DashboardPage = () => {
    const {data, isLoading, isError} = useDoctorPatients();
    const [studies, setStudies] = useState<string[]>([]);

    const { selectedPatient, selectedStudy, resetPatient, resetStudy, setPatient, setStudy } = usePatientStore();
    
    const uniquePatients = data ? [...new Map(data.map(ps => [ps.patient.id, ps])).values()] : [];
    
    const handleSelectPatient = (patientId: string) => {
        const patient = uniquePatients.find((patientStudy) => patientStudy.patient.id === patientId);
        const dataStudies = data?.filter((patientStudy) => patientStudy.patient.id === patientId);
        setStudies(dataStudies?.map((study) => study.studyId) ?? []);

        if (patient) {
            setPatient(patient.patient);
            setStudy(patient.studyId);
        }
        else {
            resetPatient();
            resetStudy();
        }

    }

    const handleSelectStudy = (studyId: string) => {
        setStudy(studyId);
    }

    { isLoading && <div>Cargando...</div> }
    { (isError || !data)  && <Navigate to="/error" />}
    return (
        <div className="p-4">

            <div className="flex justify-end gap-4 mb-4">
                <div className="bg-gray-100 p-2 rounded-lg shadow-lg">
                    <select onChange={(e) => handleSelectPatient(e.target.value)}>
                        <option value="">Selecciona un paciente</option>
                        {uniquePatients.map((patientStudy) => {
                            return (
                                <option key={patientStudy.patient.id} value={patientStudy.patient.id}>
                                    {patientStudy.patient.name ? `${patientStudy.patient.name} ${patientStudy.patient.lastName}` : patientStudy.patient.id}
                                </option>
                            )
                        })}
                    </select> 
                </div>

                <div className="bg-gray-100 p-2 rounded-lg shadow-lg">
                    <select value={selectedStudy} onChange={(e) => handleSelectStudy(e.target.value)}>
                        <option value="">Selecciona un estudio</option>
                        {studies.map((studyId) => {
                            return (
                                <option key={studyId} value={studyId}>
                                    Estudio {studyId}
                                </option>
                            )
                        })}
                    </select> 
                </div>
            </div>
            

            <h1 className="text-2xl font-bold mb-4">Dashboard</h1>
            <p>Bienvenido al dashboard de GlucoNext. Aquí podrás ver un resumen de la actividad y datos de glucosa de tus pacientes</p>
            

            <div className="mt-6 grid grid-cols-2 gap-4">
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Resumen de Glucosa</h2>
                    <p className="text-white">`Últimos datos de glucosa registrados`.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Analíticas Recientes</h2>
                    <p className="text-white">Analíticas recientes.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Recomendaciones Recientes</h2>
                    <p className="text-white">Recomendaciones basadas en los últimos datos.</p>
                </div>
                
            </div>
        </div>
    )
}
