package com.gluconext.patientgateway.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.reactive.function.client.WebClient;

import com.gluconext.patientgateway.dto.RequestData;
import com.gluconext.patientgateway.dto.RequestAnalytics;

import org.springframework.web.reactive.function.client.ExchangeStrategies;

import reactor.core.publisher.Mono;
import java.util.Map;

import org.springframework.core.ParameterizedTypeReference;
import org.springframework.web.bind.annotation.RequestBody;

@RestController
public class ApiController {

    private final WebClient webClient;

    @Value("${data.api.composer.url}")
    private String dataApiComposerUrl;
    
    @Value("${analytics.api.composer.url}")
    private String analyticsApiComposerUrl;

    @Value("${recommendation.microservice.url}")
    private String recommendationMicroserviceUrl;

    public ApiController() {
        int bufferSize = 10 * 1024 * 1024;
        ExchangeStrategies strategies = ExchangeStrategies.builder()
                .codecs(configurer -> configurer.defaultCodecs().maxInMemorySize(bufferSize))
                .build();
        this.webClient = WebClient.builder().exchangeStrategies(strategies).build();
    }

    @PostMapping("/api/data/search")
    public Mono<Map<String, Object>> getData(@RequestBody RequestData requestData) {       
        Mono<Map<String, Object>> response = webClient.post()
                .uri(dataApiComposerUrl + "/data/search")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestData)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
        return response;
    }

    @PostMapping("/api/analytics/search")
    public Mono<Map<String, Object>> getAnalytics(@RequestBody RequestAnalytics requestData) {       

        Mono<Map<String, Object>> response = webClient.post()
                .uri(analyticsApiComposerUrl + "/analytics/search")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestData)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
        return response;
    }

    @GetMapping("/api/recommendations/latest")
    public Mono<Object> getLatestRecommendations() {
        return webClient.get()
                .uri(recommendationMicroserviceUrl + "/api/recommendations/latest")
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Object>() {});
    }
}
