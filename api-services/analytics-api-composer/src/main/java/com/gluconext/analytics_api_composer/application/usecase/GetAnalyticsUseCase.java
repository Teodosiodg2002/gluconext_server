package com.gluconext.analytics_api_composer.application.usecase;

import java.util.Collections;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;

@Service
public class GetAnalyticsUseCase {
	private final AnalyticsPort _analyticsPort;

	public GetAnalyticsUseCase(AnalyticsPort analyticsPort) {
		this._analyticsPort = analyticsPort;
	}

	public ComposedAnalyticsResponse getAnalytics(AnalyticsSearchCriteria criteria) {
		try {
			List<Map<String, Object>> data = _analyticsPort.getAnalytics(criteria);
			return new ComposedAnalyticsResponse(data);
		} catch (AnalyticsUnavailableException e) {
			return new ComposedAnalyticsResponse(Collections.emptyList());
		}
	}
}
