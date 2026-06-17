package com.gluconext.data_api_composer.infrastructure.dto;

import java.util.List;
import java.util.Map;

public record DataProcessorBatchResponse(List<List<Map<String, Object>>> results) {
    public DataProcessorBatchResponse {
        results = results == null ? List.of() : List.copyOf(results);
    }
}
