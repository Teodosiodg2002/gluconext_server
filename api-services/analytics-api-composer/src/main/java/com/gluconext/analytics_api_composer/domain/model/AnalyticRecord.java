package com.gluconext.analytics_api_composer.domain.model;

public record AnalyticRecord (
    String patientId,
    String studyId,
    Double predictedGlucoseValue,
    Long predictedAt
) {
}