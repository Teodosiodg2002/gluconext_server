package com.gluconext.patientsdoctor.domain.model;

import java.time.LocalDateTime;
import java.util.UUID;

public record PatientDoctor(
        UUID id,
        String patientId,
        String doctorId,
        String studyId,
        String studyName,
        LocalDateTime createdAt,
        LocalDateTime updatedAt) {
    public PatientDoctor(String patientId, String doctorId, String studyId, String studyName) {
        this(null, patientId, doctorId, studyId, studyName, null, null);
    }
}
