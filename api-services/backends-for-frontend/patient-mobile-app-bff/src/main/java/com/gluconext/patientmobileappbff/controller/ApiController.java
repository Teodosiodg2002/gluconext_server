package com.gluconext.patientmobileappbff.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.http.HttpStatus;
import org.springframework.web.reactive.function.client.WebClient;

import com.gluconext.patientmobileappbff.dto.PatientDashboardQuery;
import com.gluconext.patientmobileappbff.dto.RequestAnalytics;
import com.gluconext.patientmobileappbff.dto.RequestData;

import org.springframework.web.reactive.function.client.ExchangeStrategies;

import reactor.core.publisher.Mono;

import java.util.LinkedHashMap;
import java.util.Map;

import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpStatusCode;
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

        Mono<Map<String, Object>> dataMono = webClient.post()
                .uri(dataApiComposerUrl + "/api/data-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(dataRequest)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});

        Mono<Map<String, Object>> analyticsMono = webClient.post()
                .uri(analyticsApiComposerUrl + "/api/analytics-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(analyticsRequest)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});

        Mono<Object> latestRecommendationMono = webClient.post()
                .uri(recommendationMicroserviceUrl + "/api/recommendations-queries/latest")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(Map.of("studyId", query.studyId(), "patientId", patientId))
                .exchangeToMono(response -> {
                    HttpStatusCode status = response.statusCode();
                    if (status.equals(HttpStatus.NOT_FOUND)) {
                        return response.releaseBody().then(Mono.just((Object) null));
                    }
                    if (status.is2xxSuccessful()) {
                        return response.bodyToMono(Object.class);
                    }
                    return response.createException().flatMap(Mono::error);
                });

        return Mono.zip(dataMono, analyticsMono, latestRecommendationMono)
                .map(t -> {
                    Map<String, Object> body = new LinkedHashMap<>();
                    body.put("data", t.getT1());
                    body.put("analytics", t.getT2());
                    body.put("latestRecommendation", t.getT3());
                    return body;
                });
    }
}
