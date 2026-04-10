package com.gluconext.analytics_api_composer.infrastructure.adapter;

import java.util.ArrayList;
import java.util.Arrays;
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
import org.springframework.web.client.HttpClientErrorException;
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
    private final List<String> baseUrls;
    private final RestTemplate restTemplate;

    public AnalyticsAdapter(
            @Value("${analytics.processor.base-urls}") String baseUrlsCsv,
            RestTemplate restTemplate) {
        this.baseUrls = Arrays.stream(baseUrlsCsv.split(","))
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .collect(Collectors.toList());
        this.restTemplate = restTemplate;
    }

    @Override
    public List<AnalyticRecord> getAnalytics(AnalyticsSearchCriteria criteria) {
        List<AnalyticRecord> combined = new ArrayList<>();
        Exception lastFailure = null;
        for (String baseUrl : baseUrls) {
            try {
                combined.addAll(fetchOne(baseUrl, criteria));
            } catch (HttpClientErrorException e) {
                if (e.getStatusCode().value() == 404) {
                    continue;
                }
                lastFailure = e;
            } catch (Exception e) {
                lastFailure = e;
            }
        }
        if (combined.isEmpty() && lastFailure != null) {
            throw new AnalyticsUnavailableException("analytics", lastFailure);
        }
        return combined;
    }

    private List<AnalyticRecord> fetchOne(String baseUrl, AnalyticsSearchCriteria criteria) {
        String url = baseUrl + "/api/analytics-queries";
        AnalyticsRequest request = AnalyticsRequestMapper.fromCriteria(criteria);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<AnalyticsRequest> requestEntity = new HttpEntity<>(request, headers);
        ResponseEntity<List<AnalyticsResponse>> response = restTemplate.exchange(
                url,
                HttpMethod.POST,
                requestEntity,
                new ParameterizedTypeReference<List<AnalyticsResponse>>() {}
        );

        List<AnalyticsResponse> body = response.getBody();
        if (body == null) {
            return List.of();
        }
        return body.stream()
                .map(AnalyticsRecordMapper::fromResponse)
                .collect(Collectors.toList());
    }
}
