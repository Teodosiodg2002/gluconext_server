package com.gluconext.analytics_api_composer.infrastructure.dto;

public record AnalyticsResponse (
    String patient_id,
    String study_id,
    Double predicted_value,
    Long predicted_at
) {
    
}
