package com.gluconext.doctorwebappbff.dto;

import java.util.List;

public record RequestData(
    String patientId,
    String studyId,
    String startDate,
    String endDate,
    List<String> dataTypes
) {
}