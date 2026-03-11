package com.gluconext.analytics_api_composer.infrastructure.dto.mapper;

import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsResponse;

public class AnalyticsRecordMapper {
    public static AnalyticRecord fromResponse (AnalyticsResponse response) {
        return new AnalyticRecord(
            response.patient_id(),
            response.study_id(),
            response.predicted_value(),
            response.predicted_at()
        );
    }

    public static AnalyticsResponse toResponse (AnalyticRecord record) {
        return new AnalyticsResponse(
            record.patientId(),
            record.studyId(),
            record.predictedValue(),
            record.predictedAt()
        );
    }
}
