package com.gluconext.data_api_composer.infrastructure.dto;

public record GlucoseProcessorResponse (
    String patient_id,
    String study_id,
    Double glucose_value,
    Long measured_at
) {
    
}
