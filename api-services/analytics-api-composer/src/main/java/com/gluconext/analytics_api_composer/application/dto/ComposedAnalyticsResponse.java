package com.gluconext.analytics_api_composer.application.dto;

import java.util.List;

import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;

public record ComposedAnalyticsResponse (
    List<AnalyticRecord> analyticsData
) {
}
