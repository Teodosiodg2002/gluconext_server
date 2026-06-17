package com.gluconext.data_api_composer.infrastructure.dto;

import java.util.List;

public record DataProcessorBatchRequest(List<DataProcessorRequest> queries) {
    public DataProcessorBatchRequest {
        queries = queries == null ? List.of() : List.copyOf(queries);
    }
}
