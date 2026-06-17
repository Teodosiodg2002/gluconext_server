package com.gluconext.data_api_composer.integration;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDateTime;
import java.util.List;
import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.adapter.DataProcessorAdapter;

import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.RecordedRequest;
import reactor.test.StepVerifier;

@SpringBootTest
@ActiveProfiles("integration")
class DataProcessorAdapterIT extends AbstractDataApiIntegrationTest {

	@Autowired
	private DataProcessorAdapter adapter;

	@Test
	@DisplayName("getData invoca el processor configurado y devuelve los registros")
	void getData_callsConfiguredProcessor() throws InterruptedException {
		// Arrange
		glucoseProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"id":"1","patient_id":"123","study_id":"456","glucose_value":100.0}]
						""")
				.setHeader("Content-Type", "application/json"));

		DataSearchCriteria criteria = new DataSearchCriteria(
				"123", "456",
				LocalDateTime.parse("2025-01-01T00:00:00"),
				LocalDateTime.parse("2025-01-31T23:59:59"),
				List.of("glucose"), null);

		// Act & Assert
		StepVerifier.create(adapter.getData(criteria))
				.assertNext(result -> {
					assertThat(result).hasSize(1);
					assertThat(result.get(0).get("patient_id")).isEqualTo("123");
				})
				.verifyComplete();

		// Assert
		RecordedRequest request = glucoseProcessor.takeRequest(5, TimeUnit.SECONDS);
		assertThat(request.getMethod()).isEqualTo("POST");
		assertThat(request.getPath()).isEqualTo("/api/data");
		assertThat(request.getBody().readUtf8()).contains("\"patientId\":\"123\"");
	}
}
