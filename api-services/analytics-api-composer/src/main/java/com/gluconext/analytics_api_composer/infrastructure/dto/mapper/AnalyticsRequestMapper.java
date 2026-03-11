package com.gluconext.analytics_api_composer.infrastructure.dto.mapper;

import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsRequest;

public class AnalyticsRequestMapper {
    public static AnalyticsRequest fromCriteria (AnalyticsSearchCriteria criteria) {
        return new AnalyticsRequest(
            criteria.patientId(),
            criteria.studyId(),
            criteria.startDate(),
            criteria.endDate()
        );
    }
}
