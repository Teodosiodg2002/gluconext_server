package com.gluconext.doctorgateway.dto;


public record RequestData(
    String patientId,
    String studyId,
    String startDate,
    String endDate,
    boolean includeGlucose,
    boolean includeActivity,
    boolean includeSleep
) {
}