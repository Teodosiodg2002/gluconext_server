package com.gluconext.analytics_api_composer.application.dto;

import java.time.LocalDateTime;

public record AnalyticsSearchRequest (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate
) {

}
