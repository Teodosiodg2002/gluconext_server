package com.gluconext.patientmobileappbff.integration;

import java.io.IOException;
import java.util.concurrent.TimeUnit;

import org.assertj.core.api.Assertions;
import java.util.stream.Stream;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.reactive.AutoConfigureWebTestClient;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.reactive.server.WebTestClient;

import com.gluconext.patientmobileappbff.support.ReactiveJwtTestSupport;

import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
@ActiveProfiles("integration")
class PatientMobileAppBffApiIT {

	private static final String PATIENT_ID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb";

	static MockWebServer dataComposerServer;
	static MockWebServer analyticsComposerServer;
	static MockWebServer recommendationServer;

	@Autowired
	private WebTestClient webTestClient;

	@DynamicPropertySource
	static void registerDownstreamUrls(DynamicPropertyRegistry registry) throws IOException {
		startServers();
		registry.add("data.api.composer.url", () -> baseUrl(dataComposerServer));
		registry.add("analytics.api.composer.url", () -> baseUrl(analyticsComposerServer));
		registry.add("recommendation.microservice.url", () -> baseUrl(recommendationServer));
	}

	private static void startServers() throws IOException {
		if (dataComposerServer == null) {
			dataComposerServer = new MockWebServer();
			dataComposerServer.start();
		}
		if (analyticsComposerServer == null) {
			analyticsComposerServer = new MockWebServer();
			analyticsComposerServer.start();
		}
		if (recommendationServer == null) {
			recommendationServer = new MockWebServer();
			recommendationServer.start();
		}
	}

	private static String baseUrl(MockWebServer server) {
		return server.url("/").toString().replaceAll("/$", "");
	}

	@AfterAll
	static void shutdownServers() throws IOException {
		if (dataComposerServer != null) {
			dataComposerServer.shutdown();
		}
		if (analyticsComposerServer != null) {
			analyticsComposerServer.shutdown();
		}
		if (recommendationServer != null) {
			recommendationServer.shutdown();
		}
	}

	@BeforeEach
	void drainPendingRequests() throws InterruptedException {
		drain(dataComposerServer);
		drain(analyticsComposerServer);
		drain(recommendationServer);
	}

	private static void drain(MockWebServer server) throws InterruptedException {
		while (server.takeRequest(50, TimeUnit.MILLISECONDS) != null) {
			// vacía peticiones pendientes entre tests
		}
	}

	@Test
	@DisplayName("POST /api/patient-dashboard sin JWT devuelve 401")
	void postPatientDashboard_withoutJwt_returnsUnauthorized() {
		// Act & Assert
		webTestClient
				.post()
				.uri("/api/patient-dashboard")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validDashboardBody())
				.exchange()
				.expectStatus().isUnauthorized();
	}

	@Test
	@DisplayName("POST /api/patient-dashboard con rol incorrecto devuelve 403")
	void postPatientDashboard_withWrongRole_returnsForbidden() {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "doctor"))
				.post()
				.uri("/api/patient-dashboard")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validDashboardBody())
				.exchange()
				.expectStatus().isForbidden();
	}

	@Test
	@DisplayName("POST /api/patient-dashboard con cuerpo inválido devuelve 400")
	void postPatientDashboard_invalidBody_returnsBadRequest() throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/patient-dashboard")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("{\"studyId\":\"study-1\"}")
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(dataComposerServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("POST /api/patient-dashboard agrega data, analytics y última recomendación")
	void postPatientDashboard_aggregatesDownstreamResponses() throws InterruptedException {
		// Arrange
		dataComposerServer.enqueue(jsonResponse("{\"data\":{\"glucose\":[]}}"));
		// Arrange
		analyticsComposerServer.enqueue(jsonResponse("{\"analytics\":{\"trend\":\"stable\"}}"));
		// Arrange
		recommendationServer.enqueue(jsonResponse("{\"recommendation\":{\"text\":\"ok\"}}"));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/patient-dashboard")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validDashboardBody())
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.data.data.glucose").isArray()
				.jsonPath("$.analytics.analytics.trend").isEqualTo("stable")
				.jsonPath("$.latestRecommendation.recommendation.text").isEqualTo("ok");

		var dataRequest = dataComposerServer.takeRequest(2, TimeUnit.SECONDS);
		Assertions.assertThat(dataRequest.getPath()).isEqualTo("/api/data-queries");
		Assertions.assertThat(dataRequest.getBody().readUtf8()).contains(PATIENT_ID);

		Assertions.assertThat(analyticsComposerServer.takeRequest(2, TimeUnit.SECONDS).getPath())
				.isEqualTo("/api/analytics-queries");
		Assertions.assertThat(recommendationServer.takeRequest(2, TimeUnit.SECONDS).getPath())
				.isEqualTo("/api/recommendations-queries/latest");
	}

	@Test
	@DisplayName("POST /api/patient-dashboard cuando un downstream falla devuelve error")
	void postPatientDashboard_whenDownstreamFails_returnsError() {
		// Arrange
		dataComposerServer.enqueue(new MockResponse().setResponseCode(500));
		// Arrange
		analyticsComposerServer.enqueue(jsonResponse("{\"analytics\":{}}"));
		// Arrange
		recommendationServer.enqueue(jsonResponse("{\"recommendation\":{}}"));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/patient-dashboard")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validDashboardBody())
				.exchange()
				.expectStatus().is5xxServerError();
	}

	@ParameterizedTest(name = "POST /api/patient-dashboard con campo faltante devuelve 400")
	@MethodSource("incompleteDashboardBodies")
	void postPatientDashboard_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/patient-dashboard")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(dataComposerServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@ParameterizedTest(name = "POST /api/last-recommendation con campo faltante devuelve 400")
	@MethodSource("incompleteLastRecommendationBodies")
	void postLastRecommendation_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/last-recommendation")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(recommendationServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("POST /api/last-recommendation con cuerpo inválido devuelve 400")
	void postLastRecommendation_invalidBody_returnsBadRequest() throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/last-recommendation")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("{}")
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(recommendationServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("POST /api/last-recommendation reenvía al servicio de recomendación")
	void postLastRecommendation_proxiesToRecommendation() throws InterruptedException {
		// Arrange
		recommendationServer.enqueue(jsonResponse("{\"recommendation\":{\"text\":\"última\"}}"));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(PATIENT_ID, "participant"))
				.post()
				.uri("/api/last-recommendation")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("""
						{
						  "patientId": "%s",
						  "studyId": "study-1",
						  "startDate": "2025-01-01",
						  "endDate": "2025-01-02"
						}
						""".formatted(PATIENT_ID))
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.recommendation.text").isEqualTo("última");

		Assertions.assertThat(recommendationServer.takeRequest(2, TimeUnit.SECONDS).getPath())
				.isEqualTo("/api/recommendations-queries/latest");
	}

	private static String validDashboardBody() {
		return """
				{
				  "studyId": "study-1",
				  "startDate": "2025-01-01",
				  "endDate": "2025-01-02",
				  "dataTypes": ["glucose"],
				  "analyticsTypes": ["trend"]
				}
				""";
	}

	private static MockResponse jsonResponse(String body) {
		return new MockResponse()
				.setHeader("Content-Type", "application/json")
				.setBody(body);
	}

	private static Stream<Arguments> incompleteDashboardBodies() {
		return Stream.of(
				Arguments.of("""
						{"startDate":"2025-01-01","endDate":"2025-01-02","dataTypes":["glucose"],"analyticsTypes":["trend"]}
						"""),
				Arguments.of("""
						{"studyId":"study-1","endDate":"2025-01-02","dataTypes":["glucose"],"analyticsTypes":["trend"]}
						"""),
				Arguments.of("""
						{"studyId":"study-1","startDate":"2025-01-01","dataTypes":["glucose"],"analyticsTypes":["trend"]}
						"""),
				Arguments.of("""
						{"studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02","analyticsTypes":["trend"]}
						"""),
				Arguments.of("""
						{"studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02","dataTypes":["glucose"]}
						"""));
	}

	private static Stream<Arguments> incompleteLastRecommendationBodies() {
		return Stream.of(
				Arguments.of("""
						{"studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02"}
						"""),
				Arguments.of("""
						{"patientId":"%s","startDate":"2025-01-01","endDate":"2025-01-02"}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","endDate":"2025-01-02"}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","startDate":"2025-01-01"}
						""".formatted(PATIENT_ID)));
	}
}
