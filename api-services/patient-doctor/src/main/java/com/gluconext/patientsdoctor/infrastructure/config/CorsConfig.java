package com.gluconext.patientsdoctor.infrastructure.config;

import java.util.stream.Stream;

import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class CorsConfig implements WebMvcConfigurer {

    /** Solo si no hay CORS_ALLOWED_ORIGIN_PATTERNS (p. ej. mvn spring-boot:run sin .env). */
    private static final String LOCAL_DEV_FALLBACK =
            "http://localhost:*,http://127.0.0.1:*,https://projects.ugr.es";

    private final String[] allowedOriginPatterns;

    public CorsConfig(Environment env) {
        String raw = env.getProperty("CORS_ALLOWED_ORIGIN_PATTERNS");
        if (raw == null || raw.isBlank()) {
            raw = LOCAL_DEV_FALLBACK;
        }
        String[] parsed = Stream.of(raw.split(","))
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .toArray(String[]::new);
        if (parsed.length == 0) {
            throw new IllegalStateException("CORS_ALLOWED_ORIGIN_PATTERNS está vacío");
        }
        this.allowedOriginPatterns = parsed;
    }

    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOriginPatterns(allowedOriginPatterns)
                .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
                .allowedHeaders("*")
                .allowCredentials(true);
    }
}
