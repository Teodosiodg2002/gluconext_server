package com.gluconext.patientsdoctor.infrastructure.controller.dto;

public record AssignPatientToStudyRequest(
    String doctorId,
    String studyId,
    String studyName
) { }
