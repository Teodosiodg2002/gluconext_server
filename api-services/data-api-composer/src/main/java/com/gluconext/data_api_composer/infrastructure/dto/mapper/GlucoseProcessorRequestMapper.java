package com.gluconext.data_api_composer.infrastructure.dto.mapper;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseProcessorRequest;

public class GlucoseProcessorRequestMapper {
    public static GlucoseProcessorRequest fromCriteria (DataSearchCriteria criteria) {
        return new GlucoseProcessorRequest(
            criteria.patientId(),
            criteria.studyId(),
            criteria.startDate(),
            criteria.endDate()
        );
    }
}
