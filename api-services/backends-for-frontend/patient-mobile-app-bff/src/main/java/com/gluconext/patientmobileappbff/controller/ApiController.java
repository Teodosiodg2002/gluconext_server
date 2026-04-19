package com.gluconext.patientmobileappbff.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.http.HttpStatus;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.server.ResponseStatusException;

import com.gluconext.patientmobileappbff.dto.RequestData;
import com.gluconext.patientmobileappbff.dto.RequestAnalytics;
import com.gluconext.patientmobileappbff.dto.RequestLatestRecommendation;
import com.gluconext.patientmobileappbff.dto.RequestRecommendations;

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

    @PostMapping("/api/data-queries")
    public Mono<Map<String, Object>> getData(
            @RequestBody RequestData requestData,
            @AuthenticationPrincipal JwtAuthenticationToken jwtToken) {
        String patientId = jwtToken.getToken().getSubject();
        RequestData requestWithAuth = new RequestData(
                patientId,
                requestData.studyId(),
                requestData.startDate(),
                requestData.endDate(),
                requestData.dataTypes()
        );
        return webClient.post()
                .uri(dataApiComposerUrl + "/api/data-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestWithAuth)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    @PostMapping("/api/analytics-queries")
    public Mono<Map<String, Object>> getAnalytics(
            @RequestBody RequestAnalytics requestData,
            @AuthenticationPrincipal JwtAuthenticationToken jwtToken) {
        String patientId = jwtToken.getToken().getSubject();
        RequestAnalytics requestWithAuth = new RequestAnalytics(
                patientId,
                requestData.studyId(),
                requestData.startDate(),
                requestData.endDate(),
                requestData.analyticsTypes()
        );
        return webClient.post()
                .uri(analyticsApiComposerUrl + "/api/analytics-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestWithAuth)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    @PostMapping("/api/recommendations-queries/latest")
    public Mono<Object> getLatestRecommendations(
            @RequestBody RequestLatestRecommendation request,
            @AuthenticationPrincipal JwtAuthenticationToken jwtToken) {
        String patientId = jwtToken.getToken().getSubject();
        return webClient.post()
                .uri(recommendationMicroserviceUrl + "/api/recommendations-queries/latest")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(Map.of("studyId", request.studyId(), "patientId", patientId))
                .retrieve()
                .onStatus(HttpStatus.NOT_FOUND::equals, response ->
                        Mono.error(new ResponseStatusException(HttpStatus.NOT_FOUND, "Recommendation not found")))
                .bodyToMono(new ParameterizedTypeReference<Object>() {});
    }

    @PostMapping("/api/recommendations-queries")
    public Mono<Map<String, Object>> getRecommendations(
            @RequestBody RequestRecommendations requestRecommendations,
            @AuthenticationPrincipal JwtAuthenticationToken jwtToken) {
        String patientId = jwtToken.getToken().getSubject();
        return webClient.post()
                .uri(recommendationMicroserviceUrl + "/api/recommendations-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestRecommendations)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }
}
