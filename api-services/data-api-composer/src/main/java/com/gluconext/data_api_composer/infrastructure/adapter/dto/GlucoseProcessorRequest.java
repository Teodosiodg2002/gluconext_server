package com.gluconext.data_api_composer.infrastructure.adapter.dto;

import java.time.LocalDateTime;

public record GlucoseProcessorRequest (
    String userId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate
) {

}
