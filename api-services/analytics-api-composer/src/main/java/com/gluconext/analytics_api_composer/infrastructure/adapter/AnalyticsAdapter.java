package com.gluconext.analytics_api_composer.infrastructure.adapter;

import java.util.List;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsRequest;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsResponse;
import com.gluconext.analytics_api_composer.infrastructure.dto.mapper.AnalyticsRecordMapper;
import com.gluconext.analytics_api_composer.infrastructure.dto.mapper.AnalyticsRequestMapper;

@Component
public class AnalyticsAdapter implements AnalyticsPort {
    private final String baseUrl;
    private final RestTemplate restTemplate;

    public AnalyticsAdapter(
            @Value("${analytics.processor.base-url}") String baseUrl,
            RestTemplate restTemplate) {
        this.baseUrl = baseUrl;
        this.restTemplate = restTemplate;
    }
    
    public List<AnalyticRecord> getAnalytics(AnalyticsSearchCriteria criteria) {
        String url = baseUrl + "/api/analytics-queries";
        AnalyticsRequest request = AnalyticsRequestMapper.fromCriteria(criteria);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<AnalyticsRequest> requestEntity = new HttpEntity<>(request, headers);
        try {
            ResponseEntity<List<AnalyticsResponse>> response = restTemplate.exchange(
                url,
                HttpMethod.POST,
                requestEntity,
                new ParameterizedTypeReference<List<AnalyticsResponse>>() {}
            );

            List<AnalyticRecord> analyticsRecords = response.getBody().stream()
            .map(AnalyticsRecordMapper::fromResponse)
            .collect(Collectors.toList());

            return analyticsRecords;
        } catch (Exception e) {
            throw new AnalyticsUnavailableException("analytics", e);
        }
    }
}
