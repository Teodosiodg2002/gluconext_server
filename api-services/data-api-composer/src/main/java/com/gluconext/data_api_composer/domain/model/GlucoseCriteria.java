package com.gluconext.data_api_composer.domain.model;

import java.time.LocalDateTime;

public class GlucoseCriteria {
    private String userId;
    private String studyId;
    private LocalDateTime startDate;
    private LocalDateTime endDate;

    public GlucoseCriteria() {}

    public GlucoseCriteria(String userId, String studyId, LocalDateTime startDate, LocalDateTime endDate) {
        this.userId = userId;
        this.studyId = studyId;
        this.startDate = startDate;
        this.endDate = endDate;
    }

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

    public String getStudyId() {
        return studyId;
    }   

    public void setStudyId(String studyId) {
        this.studyId = studyId;
    }
}
