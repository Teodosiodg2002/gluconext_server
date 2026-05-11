package com.gluconext.analytics_api_composer.application.usecase;

import java.util.Collections;

import org.springframework.stereotype.Service;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;

import reactor.core.publisher.Mono;

@Service
public class GetAnalyticsUseCase {
    private final AnalyticsPort _analyticsPort;

    public GetAnalyticsUseCase(AnalyticsPort analyticsPort) {
        this._analyticsPort = analyticsPort;
    }

    public Mono<ComposedAnalyticsResponse> getAnalytics(AnalyticsSearchCriteria criteria) {
        return _analyticsPort.getAnalytics(criteria)
                .map(ComposedAnalyticsResponse::new)
                .onErrorReturn(AnalyticsUnavailableException.class,
                        new ComposedAnalyticsResponse(Collections.emptyList()));
    }
}
