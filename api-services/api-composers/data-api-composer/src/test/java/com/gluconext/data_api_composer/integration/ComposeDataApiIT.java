package com.gluconext.data_api_composer.integration;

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
class ComposeDataApiIT extends AbstractDataApiIntegrationTest {

	@Autowired
	private WebTestClient webTestClient;

	@Test
	@DisplayName("POST /api/data-queries con un processor devuelve datos compuestos")
	void postDataQueries_singleProcessor_returnsComposedData() {
		// Arrange
		glucoseProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"id":"1","patient_id":"123","study_id":"456","glucose_value":95.0}]
						""")
				.setHeader("Content-Type", "application/json"));

		// Act & Assert
		webTestClient.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(searchBody(List.of("glucose")))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.data").isArray()
				.jsonPath("$.data.length()").isEqualTo(1)
				.jsonPath("$.data[0].glucose_value").isEqualTo(95.0);
	}

	@Test
	@DisplayName("POST /api/data-queries con dos processors fusiona resultados")
	void postDataQueries_twoProcessors_mergesResults() {
		// Arrange
		glucoseProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"id":"1","patient_id":"123","glucose_value":95.0}]
						""")
				.setHeader("Content-Type", "application/json"));
		stepProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"id":"2","patient_id":"123","steps":5000}]
						""")
				.setHeader("Content-Type", "application/json"));

		// Act & Assert
		webTestClient.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(searchBody(List.of("glucose", "step")))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.data.length()").isEqualTo(2);
	}

	@Test
	@DisplayName("POST /api/data-queries cuando un processor falla devuelve datos parciales")
	void postDataQueries_whenOneProcessorFails_returnsPartialData() {
		// Arrange
		glucoseProcessor.enqueue(new MockResponse().setResponseCode(500));
		stepProcessor.enqueue(new MockResponse()
				.setBody("""
						[{"id":"2","patient_id":"123","steps":3000}]
						""")
				.setHeader("Content-Type", "application/json"));

		// Act & Assert
		webTestClient.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(searchBody(List.of("glucose", "step")))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.data.length()").isEqualTo(1)
				.jsonPath("$.data[0].steps").isEqualTo(3000);
	}

	private static String searchBody(List<String> dataTypes) {
		String types = dataTypes.stream()
				.map(t -> "\"" + t + "\"")
				.reduce((a, b) -> a + "," + b)
				.orElse("");
		return """
				{
				  "patientId": "123",
				  "studyId": "456",
				  "startDate": "2025-01-01T00:00:00",
				  "endDate": "2025-01-31T23:59:59",
				  "dataTypes": [%s]
				}
				""".formatted(types);
	}
}
