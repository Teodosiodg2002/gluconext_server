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
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;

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
			Map.of(
				"glucose",
				List.of(new GlucoseRecord(
					"550e8400-e29b-41d4-a716-446655440099",
					"123",
					"456",
					95.0,
					1234567890L,
					1234567890L)))
		);
		when(getDataUseCase.getData(argThat(ComposeDataControllerTest::isExpectedCriteria))).thenReturn(response);

		mockMvc.perform(post("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$.data.glucose").isArray())
			.andExpect(jsonPath("$.data.glucose.length()").value(1))
			.andExpect(jsonPath("$.data.glucose[0].id").value("550e8400-e29b-41d4-a716-446655440099"))
			.andExpect(jsonPath("$.data.glucose[0].patientId").value("123"))
			.andExpect(jsonPath("$.data.glucose[0].glucoseValue").value(95));

		verify(getDataUseCase).getData(argThat(ComposeDataControllerTest::isExpectedCriteria));
	}

	private static boolean isExpectedCriteria(DataSearchCriteria c) {
		return "123".equals(c.patientId())
			&& "456".equals(c.studyId())
			&& List.of("glucose").equals(c.dataTypes());
	}
}
