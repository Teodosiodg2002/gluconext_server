package com.gluconext.doctorwebappbff.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.ReactiveSecurityContextHolder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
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
import java.util.Objects;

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
    private String recommendationUrl;

    public ApiController() {
        int bufferSize = 10 * 1024 * 1024;
        ExchangeStrategies strategies = ExchangeStrategies.builder()
                .codecs(configurer -> configurer.defaultCodecs().maxInMemorySize(bufferSize))
                .build();
        this.webClient = WebClient.builder().exchangeStrategies(strategies).build();
    }

    @PostMapping("/api/data-queries")
    public Mono<Map<String, Object>> getData(@RequestBody RequestData requestData) {    
        if (Objects.isNull(requestData) || Objects.isNull(requestData.patientId()) || Objects.isNull(requestData.studyId()) || Objects.isNull(requestData.startDate()) || Objects.isNull(requestData.endDate()) || Objects.isNull(requestData.dataTypes())) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }

        return webClient.post()
                .uri(dataApiComposerUrl + "/api/data-queries")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(requestData)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }

    @PostMapping("/api/analytics-queries")
    public Mono<Map<String, Object>> getAnalytics(@RequestBody RequestAnalytics requestAnalytics) {       
        if (Objects.isNull(requestAnalytics) || Objects.isNull(requestAnalytics.patientId()) || Objects.isNull(requestAnalytics.studyId()) || Objects.isNull(requestAnalytics.startDate()) || Objects.isNull(requestAnalytics.endDate()) || Objects.isNull(requestAnalytics.analyticsTypes())) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }

        return webClient.post()
                .uri(analyticsApiComposerUrl + "/api/analytics-queries")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(requestAnalytics)
                .retrieve()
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
                        .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {}));
    }

    @GetMapping("/api/doctors")
    public Mono<List<Map<String, Object>>> getDoctors() {
        return webClient.get()
                .uri(patientDoctorUrl + "/api/doctors")
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {});
    }

    @GetMapping("/api/studies/{studyId}/doctors/{doctorId}/patients")
    public Mono<List<String>> getStudyDoctorPatientIds(
            @PathVariable String studyId,
            @PathVariable String doctorId) {
        return webClient.get()
                .uri(patientDoctorUrl + "/api/studies/" + studyId + "/doctors/" + doctorId + "/patients")
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<List<String>>() {});
    }

    @PostMapping("/api/patients/{patientId}/doctors")
    public Mono<Void> assignPatientToDoctor(
            @PathVariable String patientId,
            @RequestBody Map<String, Object> requestBody) {
        if (Objects.isNull(requestBody) || Objects.isNull(requestBody.get("doctorId"))
                || Objects.isNull(requestBody.get("studyId")) || Objects.isNull(requestBody.get("studyName"))) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }
        return webClient.post()
                .uri(patientDoctorUrl + "/api/patients/" + patientId + "/doctors")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestBody)
                .retrieve()
                .bodyToMono(Void.class);
    }

    @DeleteMapping("/api/patients/{patientId}/doctors")
    public Mono<Void> unassignPatientFromDoctor(
            @PathVariable String patientId,
            @RequestBody Map<String, Object> requestBody) {
        if (Objects.isNull(requestBody) || Objects.isNull(requestBody.get("doctorId"))
                || Objects.isNull(requestBody.get("studyId"))) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }
        return webClient.method(org.springframework.http.HttpMethod.DELETE)
                .uri(patientDoctorUrl + "/api/patients/" + patientId + "/doctors")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestBody)
                .retrieve()
                .bodyToMono(Void.class);
    }

    @PostMapping("/api/recommendations-queries")
    public Mono<Map<String, Object>> getRecommendation(@RequestBody RequestRecommendation requestRecommendation) {
        if (Objects.isNull(requestRecommendation) || Objects.isNull(requestRecommendation.patientId()) || Objects.isNull(requestRecommendation.studyId()) || Objects.isNull(requestRecommendation.startDate()) || Objects.isNull(requestRecommendation.endDate())) {
            return Mono.error(new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid request"));
        }

        return webClient.post()
                .uri(recommendationUrl + "/api/recommendations-queries")
                .contentType(Objects.requireNonNull(MediaType.APPLICATION_JSON))
                .bodyValue(requestRecommendation)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    }
}
