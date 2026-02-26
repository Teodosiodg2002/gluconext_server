package com.gluconext.patientsdoctor.infrastructure.controller.dto;

import java.util.List;

/**
 * Petición para asignar un doctor y un estudio a una lista de pacientes.
 */
public class AssignPatientsToStudyRequest {

    private String doctorUsername;
    private String studyId;
    private List<String> patientIds;

    public String getDoctorUsername() {
        return doctorUsername;
    }

    public void setDoctorUsername(String doctorUsername) {
        this.doctorUsername = doctorUsername;
    }

    public String getStudyId() {
        return studyId;
    }

    public void setStudyId(String studyId) {
        this.studyId = studyId;
    }

    public List<String> getPatientIds() {
        return patientIds;
    }

    public void setPatientIds(List<String> patientIds) {
        this.patientIds = patientIds;
    }
}
