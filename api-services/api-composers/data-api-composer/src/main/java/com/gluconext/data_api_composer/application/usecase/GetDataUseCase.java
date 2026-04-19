package com.gluconext.data_api_composer.application.usecase;

import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

@Service
public class GetDataUseCase {

	private final DataProcessorPort dataProcessor;

	public GetDataUseCase(
		DataProcessorPort dataProcessor
	){
		this.dataProcessor = dataProcessor;
	}
	
	public ComposedDataResponse getData(DataSearchCriteria criteria) {		
		List<Map<String, Object>> data = dataProcessor.getData(criteria);
		return new ComposedDataResponse(data);
	}
}
