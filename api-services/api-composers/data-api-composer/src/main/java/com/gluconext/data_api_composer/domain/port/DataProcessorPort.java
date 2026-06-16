package com.gluconext.data_api_composer.domain.port;

import java.util.List;
import java.util.Map;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

import reactor.core.publisher.Mono;

public interface DataProcessorPort {
    Mono<List<Map<String, Object>>> getData(DataSearchCriteria criteria);

    Mono<List<List<Map<String, Object>>>> getDataBatch(List<DataSearchCriteria> criteriaList);
}
