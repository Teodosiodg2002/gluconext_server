package com.gluconext.analytics_api_composer.integration;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webtestclient.autoconfigure.AutoConfigureWebTestClient;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.reactive.server.WebTestClient;

import okhttp3.mockwebserver.MockResponse;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
@ActiveProfiles("integration")
class ComposeAnalyticsApiIT extends AbstractAnalyticsApiIntegrationTest {

	@Autowired
	private WebTestClient webTestClient;

	@Test
	@DisplayName("POST /api/analytics-queries con un processor devuelve analytics compuestos")
	void postAnalyticsQueries_singleProcessor_returnsComposedAnalytics() {
		// Arrange
		meanProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"patient_id":"123","study_id":"456","predicted_value":95.0}]
						""")
				.setHeader("Content-Type", "application/json"));

		// Act & Assert
		webTestClient.post()
				.uri("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(searchBody(List.of("glucose_mean")))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.analytics").isArray()
				.jsonPath("$.analytics.length()").isEqualTo(1)
				.jsonPath("$.analytics[0].predicted_value").isEqualTo(95.0);
	}

	@Test
	@DisplayName("POST /api/analytics-queries con dos processors fusiona resultados")
	void postAnalyticsQueries_twoProcessors_mergesResults() {
		// Arrange
		meanProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"patient_id":"123","predicted_value":95.0}]
						""")
				.setHeader("Content-Type", "application/json"));
		trendProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"patient_id":"123","trend":"up"}]
						""")
				.setHeader("Content-Type", "application/json"));

		// Act & Assert
		webTestClient.post()
				.uri("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(searchBody(List.of("glucose_mean", "glucose_trend")))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.analytics.length()").isEqualTo(2);
	}

	@Test
	@DisplayName("POST /api/analytics-queries cuando todos los processors fallan devuelve lista vacía")
	void postAnalyticsQueries_whenAllProcessorsFail_returnsEmptyAnalytics() {
		// Arrange
		meanProcessor.enqueue(new MockResponse().setResponseCode(500));

		// Act & Assert
		webTestClient.post()
				.uri("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(searchBody(List.of("glucose_mean")))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.analytics").isArray()
				.jsonPath("$.analytics.length()").isEqualTo(0);
	}

	private static String searchBody(List<String> analyticsTypes) {
		String types = analyticsTypes.stream()
				.map(t -> "\"" + t + "\"")
				.reduce((a, b) -> a + "," + b)
				.orElse("");
		return """
				{
				  "patientId": "123",
				  "studyId": "456",
				  "startDate": "2025-01-01T00:00:00",
				  "endDate": "2025-01-31T23:59:59",
				  "analyticsTypes": [%s]
				}
				""".formatted(types);
	}
}
