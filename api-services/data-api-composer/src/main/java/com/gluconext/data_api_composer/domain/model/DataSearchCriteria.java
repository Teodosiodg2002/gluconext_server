package com.gluconext.data_api_composer.domain.model;

import java.time.LocalDateTime;

public record DataSearchCriteria (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate,
    boolean includeGlucose,
    boolean includeActivity,
    boolean includeSleep
) { }
