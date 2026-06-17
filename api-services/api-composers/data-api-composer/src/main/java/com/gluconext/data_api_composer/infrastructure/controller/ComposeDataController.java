package com.gluconext.data_api_composer.infrastructure.controller;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.data_api_composer.application.dto.BatchComposedDataResponse;
import com.gluconext.data_api_composer.application.dto.BatchDataSearchRequest;
import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.application.dto.DataSearchRequest;
import com.gluconext.data_api_composer.application.dto.mapper.DataSearchMapper;
import com.gluconext.data_api_composer.application.usecase.GetDataBatchUseCase;
import com.gluconext.data_api_composer.application.usecase.GetDataUseCase;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

import reactor.core.publisher.Mono;

@RestController
public class ComposeDataController {
    private final GetDataUseCase getDataUseCase;
    private final GetDataBatchUseCase getDataBatchUseCase;

    public ComposeDataController(
            GetDataUseCase getDataUseCase,
            GetDataBatchUseCase getDataBatchUseCase) {
        this.getDataUseCase = getDataUseCase;
        this.getDataBatchUseCase = getDataBatchUseCase;
    }

    @PostMapping("/api/data-queries")
    public Mono<ComposedDataResponse> searchData(@RequestBody DataSearchRequest request) {
        DataSearchCriteria criteria = DataSearchMapper.fromRequest(request);
        return getDataUseCase.getData(criteria);
    }

    @PostMapping("/api/data-queries/batch")
    public Mono<BatchComposedDataResponse> searchDataBatch(
            @RequestBody BatchDataSearchRequest request) {
        return getDataBatchUseCase.getDataBatch(
                request.queries().stream()
                        .map(DataSearchMapper::fromRequest)
                        .toList());
    }
}
