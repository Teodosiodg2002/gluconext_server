package com.gluconext.data_api_composer.infrastructure.adapter;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

import com.gluconext.data_api_composer.domain.model.GlucoseCriteria;
import com.gluconext.data_api_composer.infrastructure.adapter.model.GlucoseProcessorRequest;

@Component
public class GlucoseDataProccesorAdapter {
    private final String baseUrl;
    private final RestTemplate restTemplate;

    public GlucoseDataProccesorAdapter(@Value("${glucose.processor.base-url}") String baseUrl) {
        this.baseUrl = baseUrl;
        this.restTemplate = new RestTemplate();
    }

    public String getGlucoseData(GlucoseCriteria criteria) {
        String url = baseUrl + "/glucose-data";
        GlucoseProcessorRequest body = new GlucoseProcessorRequest(
            criteria.getUserId(),
            criteria.getStudyId(),
            criteria.getStartDate(),
            criteria.getEndDate()
        );
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<GlucoseProcessorRequest> request = new HttpEntity<>(body, headers);
        return restTemplate.postForObject(url, request, String.class);
    }
}
