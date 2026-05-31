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

import com.gluconext.patientmobileappbff.dto.PatientDashboardQuery;
import com.gluconext.patientmobileappbff.dto.RequestAnalytics;
import com.gluconext.patientmobileappbff.dto.RequestData;
import com.gluconext.patientmobileappbff.dto.RequestRecommendation;

import org.springframework.web.reactive.function.client.ExchangeStrategies;

import reactor.core.publisher.Mono;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;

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

    /**
     * Agrega en paralelo: datos de glucosa, analytics y última recomendación.
     * Si no hay recomendación (404 en el servicio), {@code latestRecommendation} será null.
     */
    @PostMapping("/api/patient-dashboard")
    public Mono<Map<String, Object>> getPatientDashboard(
            @RequestBody PatientDashboardQuery query,
            @AuthenticationPrincipal JwtAuthenticationToken jwtToken) {
        String patientId = jwtToken.getToken().getSubject();

        if (Objects.isNull(query.studyId()) || Objects.isNull(query.startDate()) || Objects.isNull(query.endDate()) || Objects.isNull(query.dataTypes()) || Objects.isNull(query.analyticsTypes())) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }

        RequestData dataRequest = new RequestData(
                patientId,
                query.studyId(),
                query.startDate(),
                query.endDate(),
                query.dataTypes()
        );
        RequestAnalytics analyticsRequest = new RequestAnalytics(
                patientId,
                query.studyId(),
                query.startDate(),
                query.endDate(),
                query.analyticsTypes()
        );

        RequestRecommendation latestRecommendationRequest = new RequestRecommendation(
                patientId,
                query.studyId(),
                query.startDate(),
                query.endDate()
        );

        Mono<Map<String, Object>> dataMono = webClient.post()
                .uri(dataApiComposerUrl + "/api/data-queries")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(dataRequest)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});

        Mono<Map<String, Object>> analyticsMono = webClient.post()
                .uri(analyticsApiComposerUrl + "/api/analytics-queries")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(analyticsRequest)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});

        Mono<Map<String, Object>> latestRecommendationMono = webClient.post()
                .uri(recommendationMicroserviceUrl + "/api/recommendations-queries/latest")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(latestRecommendationRequest)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});


        return Mono.zip(dataMono, analyticsMono, latestRecommendationMono)
                .map(t -> {
                    Map<String, Object> body = new LinkedHashMap<>();
                    body.put("data", t.getT1());
                    body.put("analytics", t.getT2());
                    body.put("latestRecommendation", t.getT3());
                    return body;
                });
    }

    @PostMapping("/api/last-recommendation")
    public Mono<Map<String, Object>> getLastRecommendation(@RequestBody RequestRecommendation requestRecommendation) {
        if (Objects.isNull(requestRecommendation) || Objects.isNull(requestRecommendation.patientId()) || Objects.isNull(requestRecommendation.studyId()) || Objects.isNull(requestRecommendation.startDate()) || Objects.isNull(requestRecommendation.endDate())) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }

        return webClient.post()
                .uri(recommendationMicroserviceUrl + "/api/recommendations-queries/latest")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(requestRecommendation)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }
}
