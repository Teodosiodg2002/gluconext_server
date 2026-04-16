package com.gluconext.analytics_api_composer.application.mapper;

import com.gluconext.analytics_api_composer.application.dto.AnalyticsSearchRequest;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

public class AnalyticsSearchMapper {
    public static AnalyticsSearchCriteria fromRequest (AnalyticsSearchRequest request ){
        return new AnalyticsSearchCriteria(
            request.patientId(),
            request.studyId(),
            request.startDate(),
            request.endDate(),
            request.analyticsTypes()
        );
    }
}
