package com.gluconext.patientmobileappbff.dto;

import java.util.List;

public record RequestAnalytics(
    String patientId,
    String studyId,
    String startDate,
    String endDate,
    List<String> analyticsTypes
) { }