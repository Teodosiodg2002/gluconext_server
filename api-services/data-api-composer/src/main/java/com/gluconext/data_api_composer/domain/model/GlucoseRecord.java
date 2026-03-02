package com.gluconext.data_api_composer.domain.model;

public record GlucoseRecord (
    String userId,
    String studyId,
    Integer glucoseValue,
    Integer timestamp
) {
}