package com.gluconext.patientmobileappbff.dto;

public record RequestRecommendations(
    String patientId,
    String studyId,
    String startDate,
    String endDate
) { }