package com.gluconext.analytics_api_composer.application.usecase;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsProcessorPort;

@Service
public class GetAnalyticsUseCase {
	private final AnalyticsProcessorPort<AnalyticRecord> _analyticsPort;

	public GetAnalyticsUseCase(AnalyticsProcessorPort<AnalyticRecord> analyticsPort) {
		this._analyticsPort = analyticsPort;
	}

	public ComposedAnalyticsResponse getAnalytics(AnalyticsSearchCriteria criteria) {
		List<AnalyticRecord> analytics = _analyticsPort.getAnalytics(criteria);
		return new ComposedAnalyticsResponse(analytics);
	}
}
