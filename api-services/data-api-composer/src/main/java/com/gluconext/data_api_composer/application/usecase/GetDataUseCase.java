package com.gluconext.data_api_composer.application.usecase;

import java.time.LocalDateTime;

import org.springframework.stereotype.Service;

import com.gluconext.data_api_composer.domain.model.GlucoseCriteria;
import com.gluconext.data_api_composer.infrastructure.adapter.GlucoseDataProccesorAdapter;

@Service
public class GetDataUseCase {
	private final GlucoseDataProccesorAdapter glucoseProcessorClient;

	public GetDataUseCase(GlucoseDataProccesorAdapter glucoseProcessorClient) {
		this.glucoseProcessorClient = glucoseProcessorClient;
	}

	public String getGlucoseData(String userId, String studyId, LocalDateTime startDate, LocalDateTime endDate) {
		GlucoseCriteria criteria = new GlucoseCriteria(userId, studyId, startDate, endDate);
		System.out.println("GetDataUseCase: Obteniendo datos de glucosa para criteria=" + criteria);
		return glucoseProcessorClient.getGlucoseData(criteria);
	}
}
