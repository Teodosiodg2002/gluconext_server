package com.gluconext.doctorgateway;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;



import reactor.core.publisher.Mono;

@RestController
public class TestController {
    @GetMapping("/api/test")
    public Mono<java.util.Map<String, String>> test() {
        java.util.Map<String, String> response = new java.util.HashMap<>();
        response.put("message", "Hello from Doctor Gateway!");
        return Mono.just(response);
    }
}
