package com.gluconext.data_api_composer.application.usecase;

import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.data_api_composer.application.dto.BatchComposedDataResponse;
import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

import reactor.core.publisher.Mono;

@Service
public class GetDataBatchUseCase {

    private final DataProcessorPort dataProcessor;

    public GetDataBatchUseCase(DataProcessorPort dataProcessor) {
        this.dataProcessor = dataProcessor;
    }

    public Mono<BatchComposedDataResponse> getDataBatch(List<DataSearchCriteria> criteriaList) {
        if (criteriaList.isEmpty()) {
            return Mono.just(new BatchComposedDataResponse(List.of()));
        }

        return dataProcessor.getDataBatch(criteriaList)
                .map(batchResults -> batchResults.stream()
                        .map(data -> new ComposedDataResponse(data == null ? List.of() : data))
                        .toList())
                .map(BatchComposedDataResponse::new);
    }
}
