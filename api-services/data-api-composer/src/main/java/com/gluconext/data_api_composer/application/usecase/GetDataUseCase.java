package com.gluconext.data_api_composer.application.usecase;

import org.springframework.stereotype.Service;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.domain.model.StepRecord;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

@Service
public class GetDataUseCase {

	private final DataProcessorPort<GlucoseRecord> glucoseProcessor;
	private final DataProcessorPort<StepRecord> stepProcessor;

	public GetDataUseCase(DataProcessorPort<GlucoseRecord> glucoseProcessor, DataProcessorPort<StepRecord> stepProcessor) {
		this.glucoseProcessor = glucoseProcessor;
		this.stepProcessor = stepProcessor;
	}
	public ComposedDataResponse getData(DataSearchCriteria criteria) {

		List<String> types = Objects.nonNull(criteria.dataTypes()) ? criteria.dataTypes() : List.of();
		Map<String, Object> data = new LinkedHashMap<>();
		for (String type : types) {
			if (type.equals("glucose") || type.equals("all")) {
				data.put("glucose", glucoseProcessor.getData(criteria));
			} 
			if (type.equals("step") || type.equals("all")) {
				data.put("step", stepProcessor.getData(criteria));
			}
		}
		return new ComposedDataResponse(Map.copyOf(data));
	}
}
