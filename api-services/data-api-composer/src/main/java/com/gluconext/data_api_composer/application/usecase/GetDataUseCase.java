package com.gluconext.data_api_composer.application.usecase;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

@Service
public class GetDataUseCase {
	private final DataProcessorPort<GlucoseRecord> _glucosePort;

	public GetDataUseCase(DataProcessorPort<GlucoseRecord> glucosePort) {
		this._glucosePort = glucosePort;
	}

	public ComposedDataResponse getData(DataSearchCriteria criteria) {
		List<GlucoseRecord> glucose = new ArrayList<>();
		if (criteria.includeGlucose()) {
			try {
				glucose = _glucosePort.getData(criteria);
			} catch (DataUnavailableException e) {
				glucose = List.of();
			}
		}

		return new ComposedDataResponse(glucose);
	}
}
