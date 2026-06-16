package com.gluconext.data_api_composer.application.dto;

import java.time.LocalDateTime;
import java.util.List;

public record DataSearchRequest (
    String patientId,
    String studyId,
    LocalDateTime startDate,
    LocalDateTime endDate,
    List<String> dataTypes,
    Integer limit
) {

}
