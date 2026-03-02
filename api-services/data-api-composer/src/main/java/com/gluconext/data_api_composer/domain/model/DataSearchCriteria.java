package com.gluconext.data_api_composer.domain.model;

import java.time.LocalDateTime;

public record DataSearchCriteria (
    String userId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate,
    boolean includeGlucose,
    boolean includeActivity,
    boolean includeSleep
) { }
