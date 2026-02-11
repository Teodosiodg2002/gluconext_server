package com.gluconext.data_api_composer.infrastructure.adapter;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

@Component
public class GlucoseDataProccesorAdapter {
    private final String baseUrl;
    private final RestTemplate restTemplate;

    public GlucoseDataProccesorAdapter(@Value("${glucose.processor.base-url}") String baseUrl) {
        this.baseUrl = baseUrl;
        this.restTemplate = new RestTemplate();
    }

    public String getGlucoseData(String userId) {
        String url = String.format("%s/glucose-data?user_id=%s", baseUrl, userId);
        return restTemplate.getForObject(url, String.class);
    }
}
