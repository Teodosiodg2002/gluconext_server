package com.gluconext.analytics_api_composer.infrastructure.controller;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.application.dto.AnalyticsSearchRequest;
import com.gluconext.analytics_api_composer.application.mapper.AnalyticsSearchMapper;
import com.gluconext.analytics_api_composer.application.usecase.GetAnalyticsUseCase;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

import reactor.core.publisher.Mono;

@RestController
public class ComposeAnalyticsController {
    private final GetAnalyticsUseCase getAnalyticsUseCase;

    public ComposeAnalyticsController(GetAnalyticsUseCase getAnalyticsUseCase) {
        this.getAnalyticsUseCase = getAnalyticsUseCase;
    }

    @PostMapping("/api/analytics-queries")
    public Mono<ComposedAnalyticsResponse> searchAnalytics(@RequestBody AnalyticsSearchRequest request) {
        AnalyticsSearchCriteria criteria = AnalyticsSearchMapper.fromRequest(request);
        return getAnalyticsUseCase.getAnalytics(criteria);
    }
}
