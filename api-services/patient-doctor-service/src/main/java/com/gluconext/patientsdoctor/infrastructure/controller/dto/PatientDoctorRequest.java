package com.gluconext.patientsdoctor.infrastructure.controller.dto;

public class PatientDoctorRequest {
    private String patientId;
    private String doctorId;
    private String studyId;

    public String getPatientId() {
        return patientId;
    }

    public String getDoctorId() {
        return doctorId;
    }

    public String getStudyId() {
        return studyId;
    }
}
