package com.gluconext.data_api_composer.infrastructure.dto;

import com.gluconext.data_api_composer.domain.model.GlucoseRecord;

public class GlucoseRecordMapper {
    public static GlucoseRecord fromResponse (GlucoseProcessorResponse response) {
        return new GlucoseRecord(
            response.patient_id(),
            response.study_id(),
            response.glucose_value(),
            response.measured_at()
        );
    }

    public static GlucoseProcessorResponse toResponse (GlucoseRecord record) {
        return new GlucoseProcessorResponse(
            record.patientId(),
            record.studyId(),
            record.glucoseValue(),
            record.measuredAt()
        );
    }
}
