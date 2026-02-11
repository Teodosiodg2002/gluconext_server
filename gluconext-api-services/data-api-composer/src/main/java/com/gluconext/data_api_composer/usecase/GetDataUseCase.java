package com.gluconext.data_api_composer.usecase;

import org.springframework.stereotype.Service;

import com.gluconext.data_api_composer.infrastructure.adapter.GlucoseDataProccesorAdapter;

@Service
public class GetDataUseCase {
	private final GlucoseDataProccesorAdapter glucoseProcessorClient;

	public GetDataUseCase(GlucoseDataProccesorAdapter glucoseProcessorClient) {
		this.glucoseProcessorClient = glucoseProcessorClient;
	}

	public String getGlucoseData(String userId) {
        System.out.println("GetDataUseCase: Obteniendo datos de glucosa para userId=" + userId);
		return glucoseProcessorClient.getGlucoseData(userId);
	}
}
