package com.gluconext.patientsdoctor.domain.model;

import java.time.LocalDateTime;

public record PatientDoctor(
    String patientId, 
    String doctorId,
    String studyId,
    LocalDateTime createdAt, 
    LocalDateTime updatedAt
) {
    public PatientDoctor(String patientId, String doctorId, String studyId) {
        this(patientId, doctorId, studyId, null, null);
    }
}
