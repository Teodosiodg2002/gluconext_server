package com.gluconext.analytics_api_composer.domain.port;

import java.util.List;

import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

public interface AnalyticsProcessorPort{
    List<T> getAnalytics(AnalyticsSearchCriteria criteria);
}