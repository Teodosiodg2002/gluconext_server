package com.gluconext.data_api_composer.infrastructure.adapter.model;

import java.time.LocalDateTime;

public class GlucoseProcessorRequest {
    private final String userId;
    private final String studyId;
    private final LocalDateTime startDate;
    private final LocalDateTime endDate;

    public GlucoseProcessorRequest(String userId, String studyId, LocalDateTime startDate, LocalDateTime endDate) {
        this.userId = userId;
        this.studyId = studyId;
        this.startDate = startDate;
        this.endDate = endDate;
    }

    public String getUserId() {
        return userId;
    }
    public String getStudyId() {
        return studyId;
    }
    public LocalDateTime getStartDate() {
        return startDate;
    }
    public LocalDateTime getEndDate() {
        return endDate;
    }
}
