package com.gluconext.analytics_api_composer.infrastructure.controller;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.application.dto.AnalyticsSearchRequest;
import com.gluconext.analytics_api_composer.application.dto.mapper.AnalyticsSearchMapper;
import com.gluconext.analytics_api_composer.application.usecase.GetAnalyticsUseCase;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

@RestController
public class ComposeAnalyticsController {
    private final GetAnalyticsUseCase getAnalyticsUseCase;

    public ComposeAnalyticsController(GetAnalyticsUseCase getAnalyticsUseCase) {
        this.getAnalyticsUseCase = getAnalyticsUseCase;
    }

    @PostMapping("/api/analytics-queries")
    public ResponseEntity<ComposedAnalyticsResponse> searchAnalytics(@RequestBody AnalyticsSearchRequest request) {
        AnalyticsSearchCriteria criteria = AnalyticsSearchMapper.fromRequest(request);
        ComposedAnalyticsResponse result = getAnalyticsUseCase.getAnalytics(criteria);
        
        return ResponseEntity.ok()
                .contentType(MediaType.APPLICATION_JSON)
                .body(result);
        }
}
