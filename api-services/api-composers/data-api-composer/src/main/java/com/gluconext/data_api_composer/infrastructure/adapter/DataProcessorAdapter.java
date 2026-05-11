package com.gluconext.data_api_composer.infrastructure.adapter;

import java.util.Collections;
import java.util.List;
import java.util.Map;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;
import com.gluconext.data_api_composer.infrastructure.config.DataApiProperties;
import com.gluconext.data_api_composer.infrastructure.config.ProcessorEntry;
import com.gluconext.data_api_composer.infrastructure.dto.DataProcessorRequest;
import com.gluconext.data_api_composer.infrastructure.mapper.DataProcessorRequestMapper;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@Service
public class DataProcessorAdapter implements DataProcessorPort {
    private static final String ALL_DATA_TYPE = "all";

    private final Logger logger = LoggerFactory.getLogger(DataProcessorAdapter.class);
    private final WebClient webClient;
    private final DataApiProperties dataApiProperties;

    public DataProcessorAdapter(
            WebClient webClient,
            DataApiProperties dataApiProperties) {
        this.webClient = webClient;
        this.dataApiProperties = dataApiProperties;
    }

    @Override
    public Mono<List<Map<String, Object>>> getData(DataSearchCriteria criteria) {
        DataProcessorRequest request = DataProcessorRequestMapper.fromCriteria(criteria);

        return Flux.fromIterable(dataApiProperties.getProcessors())
                .filter(processor -> criteria.dataTypes().contains(processor.getDataType())
                        || criteria.dataTypes().contains(ALL_DATA_TYPE))
                .concatMap(processor -> webClient.post()
                        .uri(processor.getBaseUrl() + processor.getDataPath())
                        .contentType(MediaType.APPLICATION_JSON)
                        .bodyValue(request)
                        .retrieve()
                        .bodyToMono(new ParameterizedTypeReference<List<Map<String, Object>>>() {})
                        .defaultIfEmpty(Collections.emptyList())
                        .onErrorResume(e -> {
                            logger.error("Processor {} is unavailable", processor.getDataType(), e);
                            return Mono.just(Collections.emptyList());
                        }))
                .collectList()
                .map(lists -> lists.stream().flatMap(List::stream).toList());
    }
}
