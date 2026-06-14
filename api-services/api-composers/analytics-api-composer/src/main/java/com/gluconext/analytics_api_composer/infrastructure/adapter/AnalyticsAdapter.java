package com.gluconext.analytics_api_composer.infrastructure.adapter;

import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.WebClientResponseException;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;
import com.gluconext.analytics_api_composer.infrastructure.config.AnalyticsApiProperties;
import com.gluconext.analytics_api_composer.infrastructure.config.ProcessorEntry;
import com.gluconext.analytics_api_composer.infrastructure.dto.AnalyticsRequest;
import com.gluconext.analytics_api_composer.infrastructure.dto.mapper.AnalyticsRequestMapper;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@Service
public class AnalyticsAdapter implements AnalyticsPort {
    private static final String ALL_ANALYTICS_TYPE = "all";

    private final Logger logger = LoggerFactory.getLogger(AnalyticsAdapter.class);
    private final WebClient webClient;
    private final AnalyticsApiProperties analyticsApiProperties;

    public AnalyticsAdapter(
            WebClient webClient,
            AnalyticsApiProperties analyticsApiProperties) {
        this.webClient = webClient;
        this.analyticsApiProperties = analyticsApiProperties;
    }

    @Override
    public Mono<List<Map<String, Object>>> getAnalytics(AnalyticsSearchCriteria criteria) {
        AnalyticsRequest request = AnalyticsRequestMapper.fromCriteria(criteria);

        List<String> requestedTypes = criteria.analyticsTypes() != null
                ? criteria.analyticsTypes()
                : List.of(ALL_ANALYTICS_TYPE);

        List<ProcessorEntry> matchingProcessors = analyticsApiProperties.getProcessors().stream()
                .filter(p -> requestedTypes.contains(p.getDataType())
                        || requestedTypes.contains(ALL_ANALYTICS_TYPE))
                .toList();

        if (matchingProcessors.isEmpty()) {
            return Mono.just(Collections.emptyList());
        }

        AtomicInteger infrastructureFailures = new AtomicInteger(0);

        return Flux.fromIterable(matchingProcessors)
                .concatMap(processor -> webClient.post()
                        .uri(processor.getBaseUrl() + processor.getDataPath())
                        .contentType(MediaType.APPLICATION_JSON)
                        .bodyValue(request)
                        .retrieve()
                        .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {})
                        .defaultIfEmpty(Collections.emptyList())
                        .onErrorResume(WebClientResponseException.class, e -> {
                            if (e.getStatusCode().value() == 404) {
                                return Mono.just(Collections.emptyList());
                            }
                            logger.error("Processor {} returned error", processor.getDataType(), e);
                            infrastructureFailures.incrementAndGet();
                            return Mono.just(Collections.emptyList());
                        })
                        .onErrorResume(Exception.class, e -> {
                            logger.error("Processor {} is unavailable", processor.getDataType(), e);
                            infrastructureFailures.incrementAndGet();
                            return Mono.just(Collections.emptyList());
                        }))
                .collectList()
                .map(lists -> lists.stream().flatMap(List::stream).toList())
                .flatMap(combined -> {
                    if (combined.isEmpty()
                            && infrastructureFailures.get() == matchingProcessors.size()) {
                        return Mono.error(new AnalyticsUnavailableException(
                                "analytics",
                                new IllegalStateException("All requested analytics are unavailable")));
                    }
                    return Mono.just(combined);
                });
    }
}
