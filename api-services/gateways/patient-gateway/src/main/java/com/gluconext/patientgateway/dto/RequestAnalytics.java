package com.gluconext.patientgateway.dto;

public record RequestAnalytics(
    String patientId,
    String studyId,
    String startDate,
    String endDate
) { }