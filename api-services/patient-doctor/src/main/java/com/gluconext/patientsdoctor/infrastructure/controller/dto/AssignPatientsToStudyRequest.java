package com.gluconext.patientsdoctor.infrastructure.controller.dto;

import java.util.List;

public class AssignPatientsToStudyRequest {

    private String doctorId;
    private String studyId;
    private List<String> patientIds;

    public String getDoctorId() {
        return doctorId;
    }

    public void setDoctorId(String doctorId) {
        this.doctorId = doctorId;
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
