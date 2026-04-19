package com.gluconext.analytics_api_composer.application.dto;

import java.util.List;
import java.util.Map;

public record ComposedAnalyticsResponse(List<Map<String, Object>> analytics) {
}

