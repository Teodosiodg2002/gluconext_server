package com.gluconext.data_api_composer.infrastructure.adapter.model;

import java.time.LocalDateTime;

public class GlucoseProcessorRequest {
    private final String userId;
    private final LocalDateTime startDate;
    private final LocalDateTime endDate;

    public GlucoseProcessorRequest(String userId, LocalDateTime startDate, LocalDateTime endDate) {
        this.userId = userId;
        this.startDate = startDate;
        this.endDate = endDate;
    }

    public String getUserId() {
        return userId;
    }
    public LocalDateTime getStartDate() {
        return startDate;
    }
    public LocalDateTime getEndDate() {
        return endDate;
    }
}
