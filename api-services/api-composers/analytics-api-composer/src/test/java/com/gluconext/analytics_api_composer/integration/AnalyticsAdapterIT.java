package com.gluconext.analytics_api_composer.integration;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDateTime;
import java.util.List;
import java.util.concurrent.TimeUnit;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.infrastructure.adapter.AnalyticsAdapter;

import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.RecordedRequest;
import reactor.test.StepVerifier;

@SpringBootTest
@ActiveProfiles("integration")
class AnalyticsAdapterIT extends AbstractAnalyticsApiIntegrationTest {

	@Autowired
	private AnalyticsAdapter adapter;

	@Test
	@DisplayName("getAnalytics invoca el processor configurado y devuelve los registros")
	void getAnalytics_callsConfiguredProcessor() throws InterruptedException {
		// Arrange
		meanProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"patient_id":"123","study_id":"456","predicted_value":95.5}]
						""")
				.setHeader("Content-Type", "application/json"));

		AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
				"123", "456",
				LocalDateTime.parse("2025-01-01T00:00:00"),
				LocalDateTime.parse("2025-01-31T23:59:59"),
				List.of("glucose_mean"));

		// Act & Assert
		StepVerifier.create(adapter.getAnalytics(criteria))
				.assertNext(result -> {
					assertThat(result).hasSize(1);
					assertThat(result.get(0).get("predicted_value")).isEqualTo(95.5);
				})
				.verifyComplete();

		// Assert
		RecordedRequest request = meanProcessor.takeRequest(5, TimeUnit.SECONDS);
		assertThat(request.getMethod()).isEqualTo("POST");
		assertThat(request.getPath()).isEqualTo("/api/analytics-queries");
	}
}
