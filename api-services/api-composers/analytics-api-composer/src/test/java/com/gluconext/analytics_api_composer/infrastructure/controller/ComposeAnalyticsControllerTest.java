package com.gluconext.analytics_api_composer.infrastructure.controller;

import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.application.usecase.GetAnalyticsUseCase;
import java.util.Map;

@WebMvcTest(ComposeAnalyticsController.class)
class ComposeAnalyticsControllerTest {

	@Autowired		
	private MockMvc mockMvc;

	@MockitoBean
	private GetAnalyticsUseCase getAnalyticsUseCase;

	@Test
	@DisplayName("POST /api/analytics-queries con body válido devuelve 200 y el body del use case")
	void postAnalyticsSearch_withValidBody_returns200AndComposedAnalytics() throws Exception {
		// Arrange
		String body = """
			{
				"patientId": "123",
				"studyId": "456",
				"startDate": "2025-01-01T00:00:00",
				"endDate": "2025-01-31T23:59:59",
				"analyticsTypes": ["glucose_mean"]
			}
			""";
		ComposedAnalyticsResponse response = new ComposedAnalyticsResponse(
			List.of(Map.of(
				"patient_id", "123",
				"study_id", "456",
				"predicted_value", 95.0,
				"predicted_at", 1234567890L
			))
		);
		when(getAnalyticsUseCase.getAnalytics(argThat(ComposeAnalyticsControllerTest::isExpectedCriteria))).thenReturn(response);

		// Act & Assert
		mockMvc.perform(post("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$.analytics").isArray())
			.andExpect(jsonPath("$.analytics.length()").value(1))
			.andExpect(jsonPath("$.analytics[0].patient_id").value("123"))
			.andExpect(jsonPath("$.analytics[0].predicted_value").value(95));

		verify(getAnalyticsUseCase).getAnalytics(argThat(ComposeAnalyticsControllerTest::isExpectedCriteria));
	}

	private static boolean isExpectedCriteria(AnalyticsSearchCriteria c) {
		return "123".equals(c.patientId())
			&& "456".equals(c.studyId())
			&& c.analyticsTypes() != null
			&& c.analyticsTypes().equals(List.of("glucose_mean"));
	}
}
