import useDoctorPatients from "@/hooks/useDoctorPatients";

type StudyPatientCardProps = {
    studyId: string | undefined;
    patientId: string | undefined;
}

const StudyPatientCard = ({ studyId, patientId }: StudyPatientCardProps) => {
    const { data: doctorPatients, isLoading: isLoadingDoctorPatients, isError: isErrorDoctorPatients } = useDoctorPatients();
    const patient = doctorPatients?.find((doctorPatient) => doctorPatient.patient.id === patientId)?.patient;
    const study = doctorPatients?.find((doctorPatient) => doctorPatient.study.id === studyId)?.study;

    if (isLoadingDoctorPatients) {
        return <div>Cargando...</div>;
    }
    if (isErrorDoctorPatients) {
        return <div>Error al cargar los datos</div>;
    }
    return (
        <>
        {(!patient || !study) && <div className="text-gray-500">Selecciona un paciente y un estudio para ver los datos</div>}
        {patient && study && (
        <div className="text-gray-400 text-sm mb-4">
            <div className="flex flex-row items-center gap-4">
                <div className="text-sm text-gray-500">Estudio: {study.name}</div>
                <div className="text-sm text-gray-500">Paciente: {patient.name + " " + patient.lastName + " (" + patient.userName + ")"}</div>
            </div>
        </div>
        )}
        </>
    )
}

export default StudyPatientCard;