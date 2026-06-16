package com.gluconext.data_api_composer.infrastructure.adapter;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.atomic.AtomicInteger;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.reactive.function.client.WebClientResponseException;

import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;
import com.gluconext.data_api_composer.infrastructure.config.DataApiProperties;
import com.gluconext.data_api_composer.infrastructure.config.ProcessorEntry;
import com.gluconext.data_api_composer.infrastructure.dto.DataProcessorBatchRequest;
import com.gluconext.data_api_composer.infrastructure.dto.DataProcessorBatchResponse;
import com.gluconext.data_api_composer.infrastructure.dto.DataProcessorRequest;
import com.gluconext.data_api_composer.infrastructure.mapper.DataProcessorRequestMapper;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@Service
public class DataProcessorAdapter implements DataProcessorPort {
    private static final String ALL_DATA_TYPE = "all";
    private static final Set<String> BATCH_SUPPORTED_TYPES = Set.of("glucose", "glucose_rounded");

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

        List<ProcessorEntry> matchingProcessors = matchingProcessors(criteria);

        if (matchingProcessors.isEmpty()) {
            return Mono.just(Collections.emptyList());
        }

        AtomicInteger infrastructureFailures = new AtomicInteger(0);

        return Flux.fromIterable(matchingProcessors)
                .concatMap(processor -> callProcessor(processor, request, infrastructureFailures))
                .collectList()
                .map(lists -> lists.stream().flatMap(List::stream).toList())
                .flatMap(combined -> {
                    if (combined.isEmpty()
                            && infrastructureFailures.get() == matchingProcessors.size()) {
                        return Mono.error(new DataUnavailableException(
                                "data",
                                new IllegalStateException("All requested processors are unavailable")));
                    }
                    return Mono.just(combined);
                });
    }

    @Override
    public Mono<List<List<Map<String, Object>>>> getDataBatch(List<DataSearchCriteria> criteriaList) {
        if (criteriaList.isEmpty()) {
            return Mono.just(List.of());
        }

        int size = criteriaList.size();
        List<List<Map<String, Object>>> merged = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            merged.add(new ArrayList<>());
        }
        int[] matchingProcessorCount = new int[size];
        int[] failedProcessorCount = new int[size];

        for (int i = 0; i < size; i++) {
            matchingProcessorCount[i] = matchingProcessors(criteriaList.get(i)).size();
        }

        return Flux.fromIterable(dataApiProperties.getProcessors())
                .concatMap(processor -> processProcessorForBatch(
                        processor,
                        criteriaList,
                        merged,
                        failedProcessorCount))
                .then(Mono.fromSupplier(() -> {
                    for (int i = 0; i < size; i++) {
                        if (merged.get(i).isEmpty()
                                && failedProcessorCount[i] == matchingProcessorCount[i]
                                && matchingProcessorCount[i] > 0) {
                            merged.set(i, List.of());
                        }
                    }
                    return merged;
                }));
    }

    private Mono<Void> processProcessorForBatch(
            ProcessorEntry processor,
            List<DataSearchCriteria> criteriaList,
            List<List<Map<String, Object>>> merged,
            int[] failedProcessorCount) {
        List<Integer> indices = new ArrayList<>();
        List<DataProcessorRequest> requests = new ArrayList<>();

        for (int i = 0; i < criteriaList.size(); i++) {
            DataSearchCriteria criteria = criteriaList.get(i);
            if (matchesProcessor(criteria, processor)) {
                indices.add(i);
                requests.add(DataProcessorRequestMapper.fromCriteria(criteria));
            }
        }

        if (indices.isEmpty()) {
            return Mono.empty();
        }

        return callProcessorBatch(processor, requests)
                .doOnNext(batchResults -> {
                    for (int position = 0; position < indices.size(); position++) {
                        merged.get(indices.get(position)).addAll(batchResults.get(position));
                    }
                })
                .then()
                .onErrorResume(error -> {
                    for (int index : indices) {
                        failedProcessorCount[index]++;
                    }
                    return Mono.empty();
                });
    }

    private Mono<List<List<Map<String, Object>>>> callProcessorBatch(
            ProcessorEntry processor,
            List<DataProcessorRequest> requests) {
        if (requests.isEmpty()) {
            return Mono.just(List.of());
        }

        if (requests.size() == 1 || !supportsBatch(processor)) {
            return Flux.fromIterable(requests)
                    .concatMap(request -> callProcessor(processor, request, new AtomicInteger(0)))
                    .collectList();
        }

        return webClient.post()
                .uri(processor.getBaseUrl() + processor.getDataBatchPath())
                .contentType(MediaType.APPLICATION_JSON)
                .bodyValue(new DataProcessorBatchRequest(requests))
                .retrieve()
                .bodyToMono(DataProcessorBatchResponse.class)
                .map(DataProcessorBatchResponse::results)
                .defaultIfEmpty(List.of())
                .onErrorResume(WebClientResponseException.class, e -> {
                    if (e.getStatusCode().value() == 404) {
                        return Mono.just(emptyResults(requests.size()));
                    }
                    logger.error("Processor {} batch returned error", processor.getDataType(), e);
                    return Mono.error(e);
                })
                .onErrorResume(Exception.class, e -> {
                    logger.error("Processor {} batch is unavailable", processor.getDataType(), e);
                    return Mono.error(e);
                });
    }

    private Mono<List<Map<String, Object>>> callProcessor(
            ProcessorEntry processor,
            DataProcessorRequest request,
            AtomicInteger infrastructureFailures) {
        return webClient.post()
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
                });
    }

    private static List<List<Map<String, Object>>> emptyResults(int size) {
        List<List<Map<String, Object>>> results = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            results.add(Collections.emptyList());
        }
        return results;
    }

    private boolean supportsBatch(ProcessorEntry processor) {
        return BATCH_SUPPORTED_TYPES.contains(processor.getDataType());
    }

    private List<ProcessorEntry> matchingProcessors(DataSearchCriteria criteria) {
        return dataApiProperties.getProcessors().stream()
                .filter(processor -> matchesProcessor(criteria, processor))
                .toList();
    }

    private boolean matchesProcessor(DataSearchCriteria criteria, ProcessorEntry processor) {
        return criteria.dataTypes().contains(processor.getDataType())
                || criteria.dataTypes().contains(ALL_DATA_TYPE);
    }
}
