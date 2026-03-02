package com.gluconext.data_api_composer.infrastructure.adapter.dto;

public record GlucoseProcessorResponse (
    String user_id,
    String study_id,
    Integer glucose_value,
    Integer timestamp
) {
    
}
