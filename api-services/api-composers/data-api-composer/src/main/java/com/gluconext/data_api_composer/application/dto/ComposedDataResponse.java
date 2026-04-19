package com.gluconext.data_api_composer.application.dto;

import java.util.List;
import java.util.Map;

public record ComposedDataResponse(List<Map<String, Object>> data) {
}
