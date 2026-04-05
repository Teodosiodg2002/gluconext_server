import useDoctorPatients from "@/hooks/useDoctorPatients";
import usePatientData from "@/hooks/usePatientData";
import { DataTypes } from "@/types/DataTypes";
import { usePatientStore } from "@/stores/patientStore";
import type { UnifiedRow } from "@/types/Data";
import { useMemo, useState } from "react";
import { Navigate } from "react-router-dom";
import { toast } from "react-toastify";
import { useNavigate } from "react-router-dom";
import type { Study } from "@/types/StudyPatient";

export const DashboardPage = () => {
    const navigate = useNavigate();

    const {data: dataPatients, isLoading: isLoadingPatients, isError: isErrorPatients} = useDoctorPatients();
    const [studies, setStudies] = useState<Study[]>([]);

    const { selectedPatient, selectedStudy, resetPatient, resetStudy, setPatient, setStudy } = usePatientStore();

    const {startDate, endDate}= useMemo<{startDate: string, endDate: string}>(() => {
        return {
            startDate: new Date(Date.now() - 1000 * 60 * 60 * 24 * 30).toISOString(),
            endDate: new Date().toISOString()
        }
    }, []);

    const {data: dataPatientData, isLoading: isLoadingPatientData, isError: isErrorPatientData} = usePatientData(selectedPatient?.id ?? '', selectedStudy ?? '', startDate, endDate, ["all"]);
    const lastPatientData = useMemo((): UnifiedRow[] => {
        if (!dataPatientData) return [];
        const { glucose = [], step = [] } = dataPatientData.data;
        return [
        ...glucose.map((g) => ({
            source: DataTypes.GLUCOSE,
            id: g.id,
            measuredAt: g.measuredAt,
            glucoseValue: g.glucoseValue,
        })), 
        ...step.map((s) => ({
            source: DataTypes.STEP,
            id: s.id,
            measuredAt: s.measuredAt,
            stepCount: s.stepCount,
        })),
        ]
            .sort((a, b) => b.measuredAt - a.measuredAt)
            .slice(0, 10);
    }, [dataPatientData]);
    const uniquePatients = dataPatients ? [...new Map(dataPatients.map(ps => [ps.patient.id, ps])).values()] : [];
    
    const handleSelectPatient = (patientId: string) => {
        const patient = uniquePatients.find((patientStudy) => patientStudy.patient.id === patientId);
        const dataStudies = dataPatients?.filter((patientStudy) => patientStudy.patient.id === patientId);
        setStudies(dataStudies?.map((study) => study.study) ?? []);

        if (patient) {
            setPatient(patient.patient);
            setStudy(patient.study.id);
        }
        else {
            resetPatient();
            resetStudy();
        }
    }
    
    const formatDate = (timestamp: string | number) => {
        const date = typeof timestamp === 'number' ? new Date(timestamp) : new Date(timestamp);
        return date.toLocaleDateString('es-ES', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }

    const handleSelectStudy = (studyId: string) => {
        setStudy(studyId);
    }

    { isLoadingPatients && <div>Cargando...</div> }
    { (isErrorPatients || !dataPatients)  && <Navigate to="/error" />}

    function checkSelectedPatientAndStudy(): boolean {
        if (!selectedPatient || !selectedStudy) {
            toast.error("Selecciona un paciente y un estudio para ver los datos");
            return false;
        }
        return true;
    }
    
    function handleNavigateToGlucoseData(): void {
        if (checkSelectedPatientAndStudy()) {
            navigate(`/glucose-data/${selectedStudy}/${selectedPatient?.id}`);
        }
    }

    function handleNavigateToStepData(): void {
        if (checkSelectedPatientAndStudy()) {
            navigate(`/step-data/${selectedStudy}/${selectedPatient?.id}`);
        }
    }

    function handleNavigateToAnalytics(): void {
        if (checkSelectedPatientAndStudy()) {
            navigate(`/analytics/${selectedStudy}/${selectedPatient?.id}`);
        }
    }

    function handleNavigateToRecommendations(): void {
        if (checkSelectedPatientAndStudy()) {
            navigate(`/recommendations/${selectedStudy}/${selectedPatient?.id}`);
        }
    }

    return (
        
        <div className="p-4">
            <div className="flex justify-end gap-4 mb-16">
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
                        {studies.map((study) => {
                            return (
                                <option key={study.id} value={study.id}>
                                    {study.name}
                                </option>
                            )
                        })}
                    </select> 
                </div>
            </div>

            <div className="flex flex-col items-center">
                <h2 className="text-xl font-bold mb-4">Últimos datos</h2>
                <div className="w-2/5">
                    <div className="bg-gray-100 p-4 rounded-lg shadow-lg px-16">
                        {(!selectedPatient || !selectedStudy) && <div className="text-gray-500">Selecciona un paciente y un estudio para ver los datos</div>}
                        {isLoadingPatientData && <div>Cargando...</div>}
                        {isErrorPatientData && <div>Error al cargar los datos</div>}
                        {lastPatientData && lastPatientData.length > 0 && (
                            <div>{lastPatientData.map((data) => 
                                <div key={data.id}>
                                    {data.source === DataTypes.GLUCOSE && (<><i className="bi bi-droplet-fill"/> {data.glucoseValue} mg/dL - {formatDate(data.measuredAt)}</>)}
                                    {data.source === DataTypes.STEP && (<><i className="bi bi-person-walking"/> {data.stepCount} pasos - {formatDate(data.measuredAt)}</>)}
                                </div>
                            )}</div>
                        )}
                        {selectedPatient && selectedStudy && dataPatientData && lastPatientData?.length === 0 && <div className="text-gray-500">No hay datos de glucosa en el período seleccionado</div>}
                    </div>
                </div>
            </div>


            <div className="mt-6 grid grid-cols-2 gap-4">
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer" onClick={() => handleNavigateToGlucoseData()}>
                        <h2 className="text-lg font-semibold text-white">Resumen de Glucosa</h2>
                    <p className="text-white">Últimos datos de glucosa registrados.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer" onClick={() => handleNavigateToStepData()}>
                        <h2 className="text-lg font-semibold text-white">Resumen de Actividad Física</h2>
                    <p className="text-white">Últimos datos de actividad física registrados.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer" onClick={() => handleNavigateToAnalytics()}>
                    <h2 className="text-lg font-semibold text-white">Analíticas Recientes</h2>
                    <p className="text-white">Analíticas recientes.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer" onClick={() => handleNavigateToRecommendations()}>
                    <h2 className="text-lg font-semibold text-white">Recomendaciones Recientes</h2>
                    <p className="text-white">Recomendaciones basadas en los últimos datos.</p>
                </div>
                
            </div>
    
        </div>
    )
}

