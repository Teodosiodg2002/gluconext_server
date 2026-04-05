package com.gluconext.patientsdoctor.domain.model;

import java.util.UUID;

public record PatientWithStudy(
        UUID id,
        Patient patient,
        Study study) {
}
