package com.gluconext.data_api_composer.domain.model;

import java.time.LocalDateTime;
import java.util.List;

public record DataSearchCriteria (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate,
    List<String> dataTypes,
    Integer limit
) { }
