package com.gluconext.patientsdoctor.infrastructure.controller.dto;

public record UnassignPatientFromStudyRequest(
    String doctorId,
    String studyId
) { }
