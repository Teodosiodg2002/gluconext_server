package com.gluconext.data_api_composer.infrastructure.dto;

public record StepProcessorResponse(
        String id,
        String patient_id,
        String study_id,
        int step_count,
        Long measured_at) {
}
