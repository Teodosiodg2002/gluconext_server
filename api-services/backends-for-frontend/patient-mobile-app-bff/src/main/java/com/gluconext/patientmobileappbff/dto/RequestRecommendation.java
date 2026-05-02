package com.gluconext.patientmobileappbff.dto;

public record RequestRecommendation(
    String patientId,
    String studyId,
    String startDate,
    String endDate
) { }