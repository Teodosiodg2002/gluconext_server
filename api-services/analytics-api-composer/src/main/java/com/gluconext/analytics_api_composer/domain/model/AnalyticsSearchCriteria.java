package com.gluconext.analytics_api_composer.domain.model;

import java.time.LocalDateTime;
import java.util.List;

public record AnalyticsSearchCriteria (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate,
    List<String> analyticsTypes
) { }
