package com.gluconext.doctorgateway;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.ExchangeStrategies;
import reactor.core.publisher.Mono;
import java.util.Map;

@RestController
public class ApiController {

    private final WebClient webClient;

    // Puedes inyectar la URL por properties o usar la interna de docker-compose
    @Value("${data.api.composer.url}")
    private String dataApiComposerUrl;

    public ApiController() {
        // Aumentar el límite de buffer a 10MB
        int bufferSize = 10 * 1024 * 1024;
        ExchangeStrategies strategies = ExchangeStrategies.builder()
                .codecs(configurer -> configurer.defaultCodecs().maxInMemorySize(bufferSize))
                .build();
        this.webClient = WebClient.builder().exchangeStrategies(strategies).build();
    }

    @GetMapping("/api/data/search")
    public Mono<Map<String, Object>> getData() {
        String userId = "9fe04fdf-3f3d-42f7-a578-a138c2f20178";
        String startDate = "2026-01-01T00:00:00";
        String endDate = "2026-01-02T22:15:59";

        String requestBody = String.format("{\"userId\":\"%s\",\"startDate\":\"%s\",\"endDate\":\"%s\"}", userId, startDate, endDate);

        System.out.println("Enviando request a Data API Composer con body: " + requestBody);
        
        return webClient.post()
                .uri(dataApiComposerUrl + "/data/search")
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(requestBody)
                .retrieve()
                .bodyToMono(String.class)
                .map(response -> Map.of("message", response));
    }
}
