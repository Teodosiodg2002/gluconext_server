package com.gluconext.data_api_composer.application.dto;

import java.util.List;

import com.gluconext.data_api_composer.domain.model.GlucoseRecord;

public record ComposedDataResponse (
    List<GlucoseRecord> glucoseData
) {
}
