package com.gluconext.data_api_composer.domain.model;

public record GlucoseRecord(
        String id,
        String patientId,
        String studyId,
        Double glucoseValue,
        Long measuredAt,
        Long measuredAtRounded
) {
}