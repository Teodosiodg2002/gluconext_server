package com.gluconext.doctorwebappbff.dto;

public record RequestRecommendation(
    String patientId,
    String studyId,
    String startDate,
    String endDate
) { }