package com.gluconext.doctorwebappbff.config;


import java.util.Arrays;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.Stream;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;
import org.springframework.security.authentication.AbstractAuthenticationToken;
import org.springframework.security.config.annotation.web.reactive.EnableWebFluxSecurity;
import org.springframework.security.config.web.server.ServerHttpSecurity;
import org.springframework.security.web.server.SecurityWebFilterChain;
import org.springframework.http.HttpMethod;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;

import org.springframework.web.cors.reactive.CorsConfigurationSource;
import org.springframework.web.cors.reactive.UrlBasedCorsConfigurationSource;
import org.springframework.web.cors.CorsConfiguration;

import reactor.core.publisher.Mono;

import org.springframework.core.convert.converter.Converter;

@Configuration
@EnableWebFluxSecurity
public class SecurityConfig {

    private static final String LOCAL_DEV_FALLBACK =
            "http://localhost:*,http://127.0.0.1:*,https://projects.ugr.es";

    @Bean
    public SecurityWebFilterChain springSecurityWebFilterChain(ServerHttpSecurity http) {
        http
            .csrf(csrf -> csrf.disable())
            .cors(cors -> {})
            .authorizeExchange(
                exchanges -> exchanges
                .pathMatchers(HttpMethod.OPTIONS, "/**").permitAll()
                .pathMatchers("/actuator/health", "/actuator/prometheus").permitAll()
                .pathMatchers("/api/data/**").hasAnyRole("doctor", "admin")
                .pathMatchers("/api/data-queries").hasAnyRole("doctor", "admin")
                .pathMatchers("/api/my-patients").hasAnyRole("doctor", "admin")
                .pathMatchers("/api/analytics-queries").hasAnyRole("doctor", "admin")
                .pathMatchers("/api/recommendations-queries", "/api/recommendations-queries/**").hasAnyRole("doctor", "admin")
                .pathMatchers(HttpMethod.GET, "/api/doctors").hasAnyRole("researcher", "admin")
                .pathMatchers(HttpMethod.GET, "/api/studies/*/doctors/*/patients").hasAnyRole("researcher", "admin")
                .pathMatchers(HttpMethod.POST, "/api/patients/*/doctors").hasAnyRole("researcher", "admin")
                .pathMatchers(HttpMethod.DELETE, "/api/patients/*/doctors").hasAnyRole("researcher", "admin")
                .anyExchange().authenticated()
            )
            .oauth2ResourceServer(oauth2 ->
                oauth2.jwt(jwt -> jwt.jwtAuthenticationConverter(keycloakJwtAuthenticationConverter()))
            );
        return http.build();
    }

    @Bean
    public CorsConfigurationSource corsConfigurationSource(Environment env) {
        CorsConfiguration config = new CorsConfiguration();
        config.setAllowedOriginPatterns(Arrays.asList(parseAllowedOriginPatterns(env)));
        config.setAllowedMethods(List.of("GET", "POST", "PUT", "DELETE", "OPTIONS"));
        config.addAllowedHeader("*");
        config.setAllowCredentials(true);

        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/api/**", config);
        return source;
    }

    private static String[] parseAllowedOriginPatterns(Environment env) {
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
        return parsed;
    }


    private Converter<Jwt, Mono<AbstractAuthenticationToken>> keycloakJwtAuthenticationConverter() {
        return jwt -> {
            Collection<GrantedAuthority> authorities = extractRealmRoles(jwt);
            return Mono.just(new JwtAuthenticationToken(jwt, authorities));
        };
    }
    
    private Collection<GrantedAuthority> extractRealmRoles(Jwt jwt) {
        Map<String, Object> realmAccess = jwt.getClaim("realm_access");
        if (realmAccess == null) {
            return List.of();
        }
    
        Object rolesObj = realmAccess.get("roles");
        if (!(rolesObj instanceof List<?> roles)) {
            return List.of();
        }
    
        return roles.stream()
                .filter(r -> r instanceof String)
                .map(r -> "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .collect(Collectors.toList());
    }
}
