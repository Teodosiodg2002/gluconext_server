package com.gluconext.data_api_composer.infrastructure.mapper;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.dto.DataProcessorRequest;

public class DataProcessorRequestMapper {
    public static DataProcessorRequest fromCriteria (DataSearchCriteria criteria) {
        return new DataProcessorRequest(
            criteria.patientId(),
            criteria.studyId(),
            criteria.startDate(),
            criteria.endDate(),
            criteria.limit()
        );
    }
}
