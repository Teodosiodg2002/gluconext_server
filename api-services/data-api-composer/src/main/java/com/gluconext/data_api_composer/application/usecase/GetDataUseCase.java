package com.gluconext.data_api_composer.application.usecase;

import org.springframework.beans.factory.annotation.Qualifier;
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
	private final DataProcessorPort<GlucoseRecord> glucoseRoundedProcessor;

	public GetDataUseCase(
		@Qualifier("glucoseDataProcessorAdapter") DataProcessorPort<GlucoseRecord> glucoseProcessor,
		DataProcessorPort<StepRecord> stepProcessor, 
		@Qualifier("glucoseRoundedDataProcessorAdapter") DataProcessorPort<GlucoseRecord> glucoseRoundedProcessor	) {
		this.glucoseProcessor = glucoseProcessor;
		this.stepProcessor = stepProcessor;
		this.glucoseRoundedProcessor = glucoseRoundedProcessor;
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
			if (type.equals("glucose_rounded") || type.equals("all")) {
				data.put("glucose_rounded", glucoseRoundedProcessor.getData(criteria));
			}
		}
		return new ComposedDataResponse(Map.copyOf(data));
	}
}
