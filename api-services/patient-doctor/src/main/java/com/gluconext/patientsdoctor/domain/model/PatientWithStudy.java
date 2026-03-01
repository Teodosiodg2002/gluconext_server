package com.gluconext.patientsdoctor.domain.model;

public record PatientWithStudy(
    Patient patient,
    String studyId
) {}
