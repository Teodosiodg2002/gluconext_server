package com.gluconext.data_api_composer.infrastructure.dto;

import java.time.LocalDateTime;

public record GlucoseProcessorRequest (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate
) {

}
