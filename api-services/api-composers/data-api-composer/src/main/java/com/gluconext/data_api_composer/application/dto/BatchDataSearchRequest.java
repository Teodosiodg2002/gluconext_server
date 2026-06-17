package com.gluconext.data_api_composer.application.dto;

import java.util.List;

public record BatchDataSearchRequest(List<DataSearchRequest> queries) {
    public BatchDataSearchRequest {
        queries = queries == null ? List.of() : List.copyOf(queries);
    }
}
