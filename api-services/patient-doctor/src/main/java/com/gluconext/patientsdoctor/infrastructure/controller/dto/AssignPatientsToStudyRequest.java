package com.gluconext.patientsdoctor.infrastructure.controller.dto;

import java.util.List;

public record AssignPatientsToStudyRequest (
    String doctorId,
    String studyId,
    String studyName,
    List<String> patientIds
) { }
