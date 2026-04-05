package com.gluconext.data_api_composer.domain.model;

public record StepRecord(
        String id,
        String patientId,
        String studyId,
        int stepCount,
        Long measuredAt) {
}
