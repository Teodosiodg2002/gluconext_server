package com.gluconext.data_api_composer.infrastructure.controller;

import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.application.usecase.GetDataUseCase;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

@WebMvcTest(ComposeDataController.class)
class ComposeDataControllerTest {

	@Autowired
	private MockMvc mockMvc;

	@MockitoBean
	private GetDataUseCase getDataUseCase;

	@Test
	@DisplayName("POST /api/data-queries con body válido devuelve 200 y el body del use case")
	void postDataSearch_withValidBody_returns200AndComposedData() throws Exception {
		String body = """
			{
				"patientId": "123",
				"studyId": "456",
				"startDate": "2025-01-01T00:00:00",
				"endDate": "2025-01-31T23:59:59",
				"dataTypes": ["glucose"]
			}
			""";
		ComposedDataResponse response = new ComposedDataResponse(
			List.of(Map.of(
				"id", "550e8400-e29b-41d4-a716-446655440099",
				"patient_id", "123",
				"study_id", "456",
				"glucose_value", 95.0,
				"measured_at", 1234567890L
			))
		);
		when(getDataUseCase.getData(argThat(ComposeDataControllerTest::isExpectedCriteria))).thenReturn(response);

		mockMvc.perform(post("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$.data").isArray())
			.andExpect(jsonPath("$.data.length()").value(1))
			.andExpect(jsonPath("$.data[0].id").value("550e8400-e29b-41d4-a716-446655440099"))
			.andExpect(jsonPath("$.data[0].patient_id").value("123"))
			.andExpect(jsonPath("$.data[0].glucose_value").value(95));

		verify(getDataUseCase).getData(argThat(ComposeDataControllerTest::isExpectedCriteria));
	}

	private static boolean isExpectedCriteria(DataSearchCriteria c) {
		return "123".equals(c.patientId())
			&& "456".equals(c.studyId())
			&& List.of("glucose").equals(c.dataTypes());
	}
}
