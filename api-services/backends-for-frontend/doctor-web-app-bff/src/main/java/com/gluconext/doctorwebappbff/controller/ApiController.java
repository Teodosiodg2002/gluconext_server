package com.gluconext.doctorwebappbff.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.ReactiveSecurityContextHolder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.reactive.function.client.ExchangeStrategies;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.web.bind.annotation.RequestBody;

import reactor.core.publisher.Mono;

import java.util.List;
import java.util.Map;

import com.gluconext.doctorwebappbff.dto.RequestData;
import com.gluconext.doctorwebappbff.dto.RequestRecommendation;
import com.gluconext.doctorwebappbff.dto.RequestAnalytics;

@RestController
public class ApiController {

    private final WebClient webClient;

    @Value("${data.api.composer.url}")
    private String dataApiComposerUrl;

    @Value("${analytics.api.composer.url}")
    private String analyticsApiComposerUrl;
    
    @Value("${patient.doctor.microservice.url}")
    private String patientDoctorUrl;

    @Value("${recommendation.microservice.url}")
    private String recommendationApiComposerUrl;

    public ApiController() {
        int bufferSize = 10 * 1024 * 1024;
        ExchangeStrategies strategies = ExchangeStrategies.builder()
                .codecs(configurer -> configurer.defaultCodecs().maxInMemorySize(bufferSize))
                .build();
        this.webClient = WebClient.builder().exchangeStrategies(strategies).build();
    }

    @PostMapping("/api/data-queries")
    public Mono<Map<String, Object>> getData(@RequestBody RequestData requestData) {       
        return webClient.post()
                .uri(dataApiComposerUrl + "/api/data-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestData)
                .retrieve()
                .onStatus(HttpStatus.NOT_FOUND::equals, response ->
                        Mono.error(new ResponseStatusException(HttpStatus.NOT_FOUND, "Data not found")))
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    @PostMapping("/api/analytics-queries")
    public Mono<Map<String, Object>> getAnalytics(@RequestBody RequestAnalytics requestAnalytics) {       
        return webClient.post()
                .uri(analyticsApiComposerUrl + "/api/analytics-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestAnalytics)
                .retrieve()
                .onStatus(HttpStatus.NOT_FOUND::equals, response ->
                        Mono.error(new ResponseStatusException(HttpStatus.NOT_FOUND, "Data not found")))
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    @GetMapping("/api/my-patients")
    public Mono<Object> getMyPatients() {
        return ReactiveSecurityContextHolder.getContext()
                .map(ctx -> ctx.getAuthentication())
                .cast(Authentication.class)
                .map(Authentication::getPrincipal)
                .cast(Jwt.class)
                .map(Jwt::getSubject)
                .flatMap(doctorId -> webClient.get()
                        .uri(patientDoctorUrl + "/api/doctors/" + doctorId + "/patients")
                        .retrieve()
                        .onStatus(HttpStatus.NOT_FOUND::equals, response ->
                                Mono.error(new ResponseStatusException(HttpStatus.NOT_FOUND, "Patients not found")))
                        .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {}));
    }

    @PostMapping("/api/recommendations-queries")
    public Mono<List<Map<String, Object>>> getRecommendation(@RequestBody RequestRecommendation requestRecommendation) {
        return webClient.post()
                .uri(recommendationApiComposerUrl + "/api/recommendations-queries")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestRecommendation)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {});
    }
}
