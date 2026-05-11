package com.gluconext.analytics_api_composer.domain.port;

import java.util.List;
import java.util.Map;

import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

import reactor.core.publisher.Mono;

public interface AnalyticsPort {
    Mono<List<Map<String, Object>>> getAnalytics(AnalyticsSearchCriteria criteria);
}
