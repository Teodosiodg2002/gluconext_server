package com.gluconext.data_api_composer.infrastructure.adapter;

import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.infrastructure.adapter.dto.GlucoseProcessorResponse;

public class GlucoseRecordMapper {
    public static GlucoseRecord fromResponse (GlucoseProcessorResponse response) {
        return new GlucoseRecord(
            response.user_id(),
            response.study_id(),
            response.glucose_value(),
            response.timestamp()
        );
    }

    public static GlucoseProcessorResponse toResponse (GlucoseRecord record) {
        return new GlucoseProcessorResponse(
            record.userId(),
            record.studyId(),
            record.glucoseValue(),
            record.timestamp()
        );
    }
}
