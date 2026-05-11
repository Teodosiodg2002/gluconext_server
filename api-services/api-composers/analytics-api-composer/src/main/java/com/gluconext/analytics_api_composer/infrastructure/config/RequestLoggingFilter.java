package com.gluconext.analytics_api_composer.infrastructure.config;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ServerWebExchange;
import org.springframework.web.server.WebFilter;
import org.springframework.web.server.WebFilterChain;

import reactor.core.publisher.Mono;

@Component
public class RequestLoggingFilter implements WebFilter {

    private static final Logger log = LoggerFactory.getLogger(RequestLoggingFilter.class);
    private static final DateTimeFormatter FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    @Override
    public Mono<Void> filter(ServerWebExchange exchange, WebFilterChain chain) {
        return chain.filter(exchange)
                .doFinally(signalType -> {
                    var request = exchange.getRequest();
                    var statusCode = exchange.getResponse().getStatusCode();
                    log.info("{} | {} {} | {}",
                            LocalDateTime.now().format(FORMATTER),
                            request.getMethod(),
                            request.getURI().getPath(),
                            statusCode != null ? statusCode.value() : "N/A");
                });
    }
}
