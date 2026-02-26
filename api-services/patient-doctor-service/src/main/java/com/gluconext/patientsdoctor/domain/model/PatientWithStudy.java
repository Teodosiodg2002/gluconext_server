package com.gluconext.patientsdoctor.domain.model;

/**
 * Paciente con el estudio asociado para una relación doctor-paciente-estudio.
 */
public record PatientWithStudy(Patient patient, String studyId) {
}
