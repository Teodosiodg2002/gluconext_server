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
import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;

@WebMvcTest(ComposeAnalyticsController.class)
class ComposeAnalyticsControllerTest {

	@Autowired
	private MockMvc mockMvc;

	@MockitoBean
	private GetAnalyticsUseCase getAnalyticsUseCase;

	@Test
	@DisplayName("POST /analytics/search con body válido devuelve 200 y el body del use case")
	void postAnalyticsSearch_withValidBody_returns200AndComposedAnalytics() throws Exception {
		String body = """
			{
				"patientId": "user-1",
				"studyId": "study-1",
				"startDate": "2025-01-01T00:00:00",
				"endDate": "2025-01-31T23:59:59",
			}
			""";
		ComposedAnalyticsResponse response = new ComposedAnalyticsResponse(
			List.of(new AnalyticRecord("user-1", "study-1", 95.0, 1234567890L))
		);
		when(getAnalyticsUseCase.getAnalytics(argThat(ComposeAnalyticsControllerTest::isExpectedCriteria))).thenReturn(response);

		mockMvc.perform(post("/analytics/search")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$.analyticsData").isArray())
			.andExpect(jsonPath("$.analyticsData.length()").value(1))
			.andExpect(jsonPath("$.analyticsData[0].patientId").value("user-1"))
			.andExpect(jsonPath("$.analyticsData[0].predictedValue").value(95));

		verify(getAnalyticsUseCase).getAnalytics(argThat(ComposeAnalyticsControllerTest::isExpectedCriteria));
	}

	private static boolean isExpectedCriteria(AnalyticsSearchCriteria c) {
		return "user-1".equals(c.patientId())
			&& "study-1".equals(c.studyId());
	}
}
