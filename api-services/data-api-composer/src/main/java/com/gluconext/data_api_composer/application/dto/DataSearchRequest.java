package com.gluconext.data_api_composer.application.dto;

import java.time.LocalDateTime;

public record DataSearchRequest (
    String userId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate,
    boolean includeGlucose,
    boolean includeActivity,
    boolean includeSleep
) {

}
