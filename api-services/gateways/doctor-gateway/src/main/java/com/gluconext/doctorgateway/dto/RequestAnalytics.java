package com.gluconext.doctorgateway.dto;

public record RequestAnalytics(
    String patientId,
    String studyId,
    String startDate,
    String endDate
) { }