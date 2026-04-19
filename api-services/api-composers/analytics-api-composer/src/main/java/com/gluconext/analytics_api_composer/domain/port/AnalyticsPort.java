package com.gluconext.analytics_api_composer.domain.port;

import java.util.List;
import java.util.Map;

import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

public interface AnalyticsPort{
    List<Map<String, Object>> getAnalytics(AnalyticsSearchCriteria criteria);
}