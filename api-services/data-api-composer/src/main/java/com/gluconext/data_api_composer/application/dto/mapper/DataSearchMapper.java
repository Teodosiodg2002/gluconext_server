package com.gluconext.data_api_composer.application.dto.mapper;

import com.gluconext.data_api_composer.application.dto.DataSearchRequest;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

public class DataSearchMapper {
    public static DataSearchCriteria fromRequest (DataSearchRequest request ){
        return new DataSearchCriteria(
            request.patientId(),
            request.studyId(),
            request.startDate(),
            request.endDate(),
            request.includeGlucose(),
            request.includeActivity(),
            request.includeSleep()
        );
    }
}
