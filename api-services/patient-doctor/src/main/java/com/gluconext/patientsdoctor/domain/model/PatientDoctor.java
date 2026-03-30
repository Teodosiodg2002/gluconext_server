package com.gluconext.patientsdoctor.domain.model;

import java.time.LocalDateTime;

public record PatientDoctor(
    String patientId, 
    String doctorId,
    String studyId,
    String studyName,
    LocalDateTime createdAt, 
    LocalDateTime updatedAt
) {
    public PatientDoctor(String patientId, String doctorId, String studyId, String studyName) {
        this(patientId, doctorId, studyId, studyName, null, null);
    }
}
