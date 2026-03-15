package com.gluconext.doctorgateway.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.ReactiveSecurityContextHolder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.reactive.function.client.WebClient;

import com.gluconext.doctorgateway.dto.RequestData;

import org.springframework.web.reactive.function.client.ExchangeStrategies;

import reactor.core.publisher.Mono;

import java.util.List;
import java.util.Map;

import org.springframework.core.ParameterizedTypeReference;
import org.springframework.web.bind.annotation.RequestBody;

@RestController
public class ApiController {

    private final WebClient webClient;

    @Value("${data.api.composer.url}")
    private String dataApiComposerUrl;
    
    @Value("${patient.doctor.url}")
    private String patientDoctorUrl;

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
                .uri(dataApiComposerUrl + "/api/data/search")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestData)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {});
    System.out.println("Response: " + response);
            return response;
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
                        .uri(patientDoctorUrl + "/api/patient-doctor/doctors/" + doctorId + "/patients")
                        .retrieve()
                        .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {}));
    }
}
