package com.gluconext.analytics_api_composer.infrastructure.dto;

import java.time.LocalDateTime;

public record AnalyticsRequest (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate
) {

}
