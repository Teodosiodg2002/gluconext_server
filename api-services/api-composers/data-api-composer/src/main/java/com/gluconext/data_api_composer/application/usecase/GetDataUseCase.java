package com.gluconext.data_api_composer.application.usecase;

import org.springframework.stereotype.Service;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

import reactor.core.publisher.Mono;

@Service
public class GetDataUseCase {

    private final DataProcessorPort dataProcessor;

    public GetDataUseCase(DataProcessorPort dataProcessor) {
        this.dataProcessor = dataProcessor;
    }

    public Mono<ComposedDataResponse> getData(DataSearchCriteria criteria) {
        return dataProcessor.getData(criteria)
                .map(ComposedDataResponse::new);
    }
}
