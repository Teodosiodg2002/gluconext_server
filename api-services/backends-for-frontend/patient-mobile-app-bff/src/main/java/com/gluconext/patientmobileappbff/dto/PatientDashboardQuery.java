package com.gluconext.patientmobileappbff.dto;

import java.util.List;

public record PatientDashboardQuery(
        String studyId,
        String startDate,
        String endDate,
        List<String> dataTypes,
        List<String> analyticsTypes
) {}
