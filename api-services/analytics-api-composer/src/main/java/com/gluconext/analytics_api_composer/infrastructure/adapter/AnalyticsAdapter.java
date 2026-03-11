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
import com.gluconext.analytics_api_composer.domain.port.AnalyticsProcessorPort;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsProcessorRequest;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsProcessorResponse;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsRecordMapper;
import com.gluconext.analytics_api_composer.infrastructure.dto.mapper.AnalyticsProcessorRequestMapper;

@Component
public class AnalyticsAdapter implements AnalyticsProcessorPort<AnalyticRecord> {
    private final String baseUrl;
    private final RestTemplate restTemplate;

    public AnalyticsAdapter(@Value("${analytics.processor.base-url}") String baseUrl) {
        this.baseUrl = baseUrl;
        this.restTemplate = new RestTemplate();
    }

    
    public List<AnalyticRecord> getAnalytics(AnalyticsSearchCriteria criteria) {
        String url = baseUrl + "/api/analytics";
        AnalyticsProcessorRequest request = AnalyticsProcessorRequestMapper.fromCriteria(criteria);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<AnalyticsProcessorRequest> requestEntity = new HttpEntity<>(request, headers);
        try {
            ResponseEntity<List<AnalyticsProcessorResponse>> response = restTemplate.exchange(
                url,
                HttpMethod.POST,
                requestEntity,
                new ParameterizedTypeReference<List<AnalyticsProcessorResponse>>() {}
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
