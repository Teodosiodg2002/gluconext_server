package com.gluconext.data_api_composer.domain.model;

public record GlucoseRecord (
    String patientId,
    String studyId,
    Double glucoseValue,
    Long measuredAt
) {
}