package com.gluconext.analytics_api_composer.infrastructure.adapter;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestTemplate;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;
import com.gluconext.analytics_api_composer.infrastructure.config.AnalyticsApiProperties;
import com.gluconext.analytics_api_composer.infrastructure.config.ProcessorEntry;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsRequest;
import com.gluconext.analytics_api_composer.infrastructure.dto.mapper.AnalyticsRequestMapper;

@Service
public class AnalyticsAdapter implements AnalyticsPort {
    private static final String ALL_ANALYTICS_TYPE = "all";

    private final Logger logger = LoggerFactory.getLogger(AnalyticsAdapter.class);
    private final RestTemplate restTemplate;
    private final AnalyticsApiProperties analyticsApiProperties;

    public AnalyticsAdapter(
            RestTemplate restTemplate,
            AnalyticsApiProperties analyticsApiProperties) {
        this.restTemplate = restTemplate;
        this.analyticsApiProperties = analyticsApiProperties;
    }

    @Override
    public List<Map<String, Object>> getAnalytics(AnalyticsSearchCriteria criteria) {
        AnalyticsRequest request = AnalyticsRequestMapper.fromCriteria(criteria);

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<AnalyticsRequest> requestEntity = new HttpEntity<>(request, headers);

        List<String> requestedTypes = criteria.analyticsTypes() != null
                ? criteria.analyticsTypes()
                : List.of(ALL_ANALYTICS_TYPE);

        List<Map<String, Object>> combined = new ArrayList<>();
        Exception lastFailure = null;

        for (ProcessorEntry processor : analyticsApiProperties.getProcessors()) {
            if (!requestedTypes.contains(processor.getDataType())
                    && !requestedTypes.contains(ALL_ANALYTICS_TYPE)) {
                continue;
            }
            try {
                ResponseEntity<List<Map<String, Object>>> response = restTemplate.exchange(
                        processor.getBaseUrl() + processor.getDataPath(),
                        HttpMethod.POST,
                        requestEntity,
                        new ParameterizedTypeReference<List<Map<String, Object>>>() {}
                );

                List<Map<String, Object>> body = response.getBody();
                if (body != null) {
                    combined.addAll(body);
                }
            } catch (HttpClientErrorException e) {
                if (e.getStatusCode().value() == 404) {
                    continue;
                }
                logger.error("Processor {} returned error", processor.getDataType(), e);
                lastFailure = e;
            } catch (RestClientException e) {
                logger.error("Processor " + processor.getDataType() + " is unavailable", e);
                lastFailure = e;
            }
        }

        if (combined.isEmpty() && lastFailure != null) {
            throw new AnalyticsUnavailableException("analytics", lastFailure);
        }
        return combined;
    }
}
