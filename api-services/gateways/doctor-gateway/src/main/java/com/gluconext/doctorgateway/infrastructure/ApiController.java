package com.gluconext.doctorgateway.infrastructure;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.ExchangeStrategies;

import reactor.core.publisher.Mono;

import java.util.Map;

import org.springframework.web.bind.annotation.RequestBody;

import com.gluconext.doctorgateway.infrastructure.RequestData;

@RestController
public class ApiController {

    private final WebClient webClient;

    @Value("${data.api.composer.url}")
    private String dataApiComposerUrl;

    public ApiController() {
        int bufferSize = 10 * 1024 * 1024;
        ExchangeStrategies strategies = ExchangeStrategies.builder()
                .codecs(configurer -> configurer.defaultCodecs().maxInMemorySize(bufferSize))
                .build();
        this.webClient = WebClient.builder().exchangeStrategies(strategies).build();
    }

    @GetMapping("/api/data/search")
    public Mono<Map<String, Object>> getData(@RequestBody RequestData requestData) {

        System.out.println("Enviando request a Data API Composer con body: " + requestData);
        
        return webClient.post()
                .uri(dataApiComposerUrl + "/data/search")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestData)
                .retrieve()
                .bodyToMono(String.class)
                .map(response -> Map.of("message", response));
    }
}
