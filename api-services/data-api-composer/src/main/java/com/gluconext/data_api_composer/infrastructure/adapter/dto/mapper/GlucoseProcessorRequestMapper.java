package com.gluconext.data_api_composer.infrastructure.adapter.dto.mapper;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.adapter.dto.GlucoseProcessorRequest;

public class GlucoseProcessorRequestMapper {
    public static GlucoseProcessorRequest fromCriteria (DataSearchCriteria criteria) {
        return new GlucoseProcessorRequest(
            criteria.userId(),
            criteria.studyId(),
            criteria.startDate(),
            criteria.endDate()
        );
    }
}
