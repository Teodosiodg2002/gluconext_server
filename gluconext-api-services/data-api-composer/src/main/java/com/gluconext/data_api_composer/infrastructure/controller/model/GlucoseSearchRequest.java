package com.gluconext.data_api_composer.infrastructure.controller.model;

import java.time.LocalDateTime;

public class GlucoseSearchRequest {
    private String userId;
    private LocalDateTime startDate;
    private LocalDateTime endDate;

    public String getUserId() {
        return userId;
    }
    public void setUserId(String userId) {
        this.userId = userId;
    }
    public LocalDateTime getStartDate() {
        return startDate;
    }
    public void setStartDate(LocalDateTime startDate) {
        this.startDate = startDate;
    }
    public LocalDateTime getEndDate() {
        return endDate;
    }
    public void setEndDate(LocalDateTime endDate) {
        this.endDate = endDate;
    }
}
