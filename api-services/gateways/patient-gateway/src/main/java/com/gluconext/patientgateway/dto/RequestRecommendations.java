package com.gluconext.patientgateway.dto;

public record RequestRecommendations(
    String patientId,
    String studyId,
    String startDate,
    String endDate
) { }