package com.gluconext.analytics_api_composer.infrastructure.dto;

import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;

public class AnalyticsRecordMapper {
    public static AnalyticRecord fromResponse (AnalyticsProcessorResponse response) {
        return new AnalyticRecord(
            response.patient_id(),
            response.study_id(),
            response.analytics_value(),
            response.measured_at()
        );
    }

    public static AnalyticsProcessorResponse toResponse (AnalyticRecord record) {
        return new AnalyticsProcessorResponse(
            record.patientId(),
            record.studyId(),
            record.analyticsValue(),
            record.measuredAt()
        );
    }
}
