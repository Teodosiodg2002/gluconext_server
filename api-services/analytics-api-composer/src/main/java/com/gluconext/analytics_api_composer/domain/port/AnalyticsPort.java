package com.gluconext.analytics_api_composer.domain.port;

import java.util.List;

import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

public interface AnalyticsPort{
    List<AnalyticRecord> getAnalytics(AnalyticsSearchCriteria criteria);
}