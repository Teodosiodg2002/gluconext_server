package com.gluconext.patientsdoctor.domain.model;

import java.time.LocalDateTime;

public record PatientDoctor(
    String patientId, 
    String doctorId, 
    LocalDateTime createdAt, 
    LocalDateTime updatedAt) {
}
