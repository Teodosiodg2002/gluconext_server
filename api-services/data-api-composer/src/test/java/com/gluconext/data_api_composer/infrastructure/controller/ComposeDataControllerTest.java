package com.gluconext.data_api_composer.infrastructure.controller;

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
	@DisplayName("POST /data/search con body válido devuelve 200 y el body del use case")
	void postDataSearch_withValidBody_returns200AndComposedData() throws Exception {
		// Arrange
		String body = """
			{
				"patientId": "123",
				"studyId": "456",
				"startDate": "2025-01-01T00:00:00",
				"endDate": "2025-01-31T23:59:59",
				"includeGlucose": true,
				"includeActivity": false,
				"includeSleep": false
			}
			""";
		ComposedDataResponse response = new ComposedDataResponse(
			List.of(new GlucoseRecord("123", "456", 95.0, 1234567890L))
		);
		when(getDataUseCase.getData(argThat(ComposeDataControllerTest::isExpectedCriteria))).thenReturn(response);

		// Act & Assert
		mockMvc.perform(post("/data/search")
				.contentType(MediaType.APPLICATION_JSON)
				.content(body))
			.andExpect(status().isOk())
			.andExpect(jsonPath("$.glucoseData").isArray())
			.andExpect(jsonPath("$.glucoseData.length()").value(1))
			.andExpect(jsonPath("$.glucoseData[0].patientId").value("123"))
			.andExpect(jsonPath("$.glucoseData[0].glucoseValue").value(95));

		verify(getDataUseCase).getData(argThat(ComposeDataControllerTest::isExpectedCriteria));
	}

	private static boolean isExpectedCriteria(DataSearchCriteria c) {
		return "123".equals(c.patientId())
			&& "456".equals(c.studyId())
			&& c.includeGlucose()
			&& !c.includeActivity()
			&& !c.includeSleep();
	}
}
