package com.gluconext.patientsdoctor.application;

import java.util.List;

import org.springframework.stereotype.Service;

/**
 * Asigna un doctor y un estudio a una lista de pacientes.
 * Reutiliza {@link CreatePatientDoctorUsecase} para cada paciente (misma regla de negocio).
 */
@Service
public class AssignPatientsToDoctorStudyUseCase {

    private final CreatePatientDoctorUsecase createPatientDoctorUsecase;

    public AssignPatientsToDoctorStudyUseCase(CreatePatientDoctorUsecase createPatientDoctorUsecase) {
        this.createPatientDoctorUsecase = createPatientDoctorUsecase;
    }

    public void assign(String doctorId, String studyId, List<String> patientIds) {
        if (patientIds == null) {
            return;
        }
        for (String patientId : patientIds) {
            createPatientDoctorUsecase.createPatientDoctor(patientId, doctorId, studyId);
        }
    }
}
