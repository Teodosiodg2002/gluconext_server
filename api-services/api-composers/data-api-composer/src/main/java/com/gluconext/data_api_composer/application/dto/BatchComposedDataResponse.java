package com.gluconext.data_api_composer.application.dto;

import java.util.List;

public record BatchComposedDataResponse(List<ComposedDataResponse> results) {
    public BatchComposedDataResponse {
        results = results == null ? List.of() : List.copyOf(results);
    }
}
