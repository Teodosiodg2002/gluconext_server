package com.gluconext.doctorwebappbff.integration;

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

import com.gluconext.doctorwebappbff.support.ReactiveJwtTestSupport;

import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
@ActiveProfiles("integration")
class DoctorWebAppBffApiIT {

	private static final String DOCTOR_ID = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa";
	private static final String PATIENT_ID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb";

	static MockWebServer patientDoctorServer;
	static MockWebServer dataComposerServer;
	static MockWebServer analyticsComposerServer;
	static MockWebServer recommendationServer;

	@Autowired
	private WebTestClient webTestClient;

	@DynamicPropertySource
	static void registerDownstreamUrls(DynamicPropertyRegistry registry) throws IOException {
		startServers();
		registry.add("patient.doctor.microservice.url", () -> baseUrl(patientDoctorServer));
		registry.add("data.api.composer.url", () -> baseUrl(dataComposerServer));
		registry.add("analytics.api.composer.url", () -> baseUrl(analyticsComposerServer));
		registry.add("recommendation.microservice.url", () -> baseUrl(recommendationServer));
	}

	private static void startServers() throws IOException {
		if (patientDoctorServer == null) {
			patientDoctorServer = new MockWebServer();
			patientDoctorServer.start();
		}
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
		if (patientDoctorServer != null) {
			patientDoctorServer.shutdown();
		}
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
		drain(patientDoctorServer);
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
	@DisplayName("GET /api/doctors sin JWT devuelve 401")
	void getDoctors_withoutJwt_returnsUnauthorized() {
		// Act & Assert
		webTestClient
				.get()
				.uri("/api/doctors")
				.exchange()
				.expectStatus().isUnauthorized();
	}

	@Test
	@DisplayName("GET /api/doctors con rol doctor devuelve 403")
	void getDoctors_withDoctorRole_returnsForbidden() {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.get()
				.uri("/api/doctors")
				.exchange()
				.expectStatus().isForbidden();
	}

	@Test
	@DisplayName("GET /api/doctors reenvía a patient-doctor y devuelve la lista")
	void getDoctors_proxiesToPatientDoctor() {
		// Arrange
		patientDoctorServer.enqueue(jsonResponse("""
				[{"id":"%s","name":"María","lastName":"López","userName":"maria","email":"m@test.com","roles":["doctor"]}]
				""".formatted(DOCTOR_ID)));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.get()
				.uri("/api/doctors")
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$[0].id").isEqualTo(DOCTOR_ID)
				.jsonPath("$[0].name").isEqualTo("María");
	}

	@Test
	@DisplayName("GET /api/my-patients usa el subject del JWT como doctorId")
	void getMyPatients_usesJwtSubjectAndProxies() throws InterruptedException {
		// Arrange
		patientDoctorServer.enqueue(jsonResponse("""
				[{"id":"rel-1","patient":{"id":"%s","name":"Ana"},"study":{"id":"study-1","name":"S1"}}]
				""".formatted(PATIENT_ID)));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.get()
				.uri("/api/my-patients")
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$[0].patient.id").isEqualTo(PATIENT_ID);

		var request = patientDoctorServer.takeRequest(2, TimeUnit.SECONDS);
		Assertions.assertThat(request.getPath()).isEqualTo("/api/doctors/" + DOCTOR_ID + "/patients");
	}

	@Test
	@DisplayName("POST /api/data-queries con rol researcher devuelve 403")
	void postDataQueries_withResearcherRole_returnsForbidden() {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validDataBody())
				.exchange()
				.expectStatus().isForbidden();
	}

	@Test
	@DisplayName("POST /api/data-queries con cuerpo inválido devuelve 400 sin llamar al composer")
	void postDataQueries_invalidBody_returnsBadRequest() throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("{}")
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(dataComposerServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("POST /api/data-queries válido reenvía al data-api-composer")
	void postDataQueries_validBody_proxiesToComposer() throws InterruptedException {
		// Arrange
		dataComposerServer.enqueue(jsonResponse("{\"data\":[]}"));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validDataBody())
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.data").isArray();

		Assertions.assertThat(dataComposerServer.takeRequest(2, TimeUnit.SECONDS).getPath())
				.isEqualTo("/api/data-queries");
	}

	@Test
	@DisplayName("POST /api/analytics-queries con cuerpo inválido devuelve 400")
	void postAnalyticsQueries_invalidBody_returnsBadRequest() throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("{}")
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(analyticsComposerServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("POST /api/analytics-queries válido reenvía al analytics-api-composer")
	void postAnalyticsQueries_validBody_proxiesToComposer() throws InterruptedException {
		// Arrange
		analyticsComposerServer.enqueue(jsonResponse("{\"analytics\":{}}"));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validAnalyticsBody())
				.exchange()
				.expectStatus().isOk();

		Assertions.assertThat(analyticsComposerServer.takeRequest(2, TimeUnit.SECONDS).getPath())
				.isEqualTo("/api/analytics-queries");
	}

	@Test
	@DisplayName("POST /api/patients/{id}/doctors con cuerpo incompleto devuelve 400")
	void assignPatient_invalidBody_returnsBadRequest() throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.post()
				.uri("/api/patients/{patientId}/doctors", PATIENT_ID)
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("{\"doctorId\":\"%s\"}".formatted(DOCTOR_ID))
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(patientDoctorServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("POST /api/patients/{id}/doctors con cuerpo válido reenvía a patient-doctor")
	void assignPatient_validBody_proxiesToPatientDoctor() throws InterruptedException {
		// Arrange
		patientDoctorServer.enqueue(new MockResponse().setResponseCode(204));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.post()
				.uri("/api/patients/{patientId}/doctors", PATIENT_ID)
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("""
						{
						  "doctorId": "%s",
						  "studyId": "study-1",
						  "studyName": "Estudio 1"
						}
						""".formatted(DOCTOR_ID))
				.exchange()
				.expectStatus().isOk();

		var request = patientDoctorServer.takeRequest(2, TimeUnit.SECONDS);
		Assertions.assertThat(request.getPath()).isEqualTo("/api/patients/" + PATIENT_ID + "/doctors");
	}

	@Test
	@DisplayName("POST /api/recommendations-queries con cuerpo inválido devuelve 400")
	void postRecommendationsQueries_invalidBody_returnsBadRequest() throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/recommendations-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("{}")
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(recommendationServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("GET /api/studies/{studyId}/doctors/{doctorId}/patients reenvía a patient-doctor")
	void getStudyDoctorPatientIds_proxiesToPatientDoctor() throws InterruptedException {
		// Arrange
		patientDoctorServer.enqueue(jsonResponse("[\"%s\"]".formatted(PATIENT_ID)));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.get()
				.uri("/api/studies/{studyId}/doctors/{doctorId}/patients", "study-1", DOCTOR_ID)
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$[0]").isEqualTo(PATIENT_ID);

		var request = patientDoctorServer.takeRequest(2, TimeUnit.SECONDS);
		Assertions.assertThat(request.getPath())
				.isEqualTo("/api/studies/study-1/doctors/" + DOCTOR_ID + "/patients");
	}

	@ParameterizedTest(name = "POST /api/data-queries con campo faltante devuelve 400")
	@MethodSource("incompleteDataQueryBodies")
	void postDataQueries_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/data-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(dataComposerServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@ParameterizedTest(name = "POST /api/analytics-queries con campo faltante devuelve 400")
	@MethodSource("incompleteAnalyticsQueryBodies")
	void postAnalyticsQueries_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/analytics-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(analyticsComposerServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@ParameterizedTest(name = "POST /api/recommendations-queries con campo faltante devuelve 400")
	@MethodSource("incompleteRecommendationBodies")
	void postRecommendationsQueries_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/recommendations-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(recommendationServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@ParameterizedTest(name = "POST assign patient con campo faltante devuelve 400")
	@MethodSource("incompleteAssignPatientBodies")
	void assignPatient_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.post()
				.uri("/api/patients/{patientId}/doctors", PATIENT_ID)
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(patientDoctorServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@ParameterizedTest(name = "DELETE unassign patient con campo faltante devuelve 400")
	@MethodSource("incompleteUnassignPatientBodies")
	void unassignPatient_missingField_returnsBadRequest(String body) throws InterruptedException {
		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.method(org.springframework.http.HttpMethod.DELETE)
				.uri("/api/patients/{patientId}/doctors", PATIENT_ID)
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(body)
				.exchange()
				.expectStatus().isBadRequest();

		Assertions.assertThat(patientDoctorServer.takeRequest(200, TimeUnit.MILLISECONDS)).isNull();
	}

	@Test
	@DisplayName("DELETE /api/patients/{id}/doctors con cuerpo válido reenvía a patient-doctor")
	void unassignPatient_validBody_proxiesToPatientDoctor() throws InterruptedException {
		// Arrange
		patientDoctorServer.enqueue(new MockResponse().setResponseCode(204));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs("user", "researcher"))
				.method(org.springframework.http.HttpMethod.DELETE)
				.uri("/api/patients/{patientId}/doctors", PATIENT_ID)
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue("""
						{
						  "doctorId": "%s",
						  "studyId": "study-1"
						}
						""".formatted(DOCTOR_ID))
				.exchange()
				.expectStatus().isOk();

		var request = patientDoctorServer.takeRequest(2, TimeUnit.SECONDS);
		Assertions.assertThat(request.getMethod()).isEqualTo("DELETE");
		Assertions.assertThat(request.getPath()).isEqualTo("/api/patients/" + PATIENT_ID + "/doctors");
	}

	@Test
	@DisplayName("POST /api/recommendations-queries válido reenvía al servicio de recomendación")
	void postRecommendationsQueries_validBody_proxiesToRecommendation() throws InterruptedException {
		// Arrange
		recommendationServer.enqueue(jsonResponse("{\"items\":[]}"));

		// Act & Assert
		webTestClient
				.mutateWith(ReactiveJwtTestSupport.authenticatedAs(DOCTOR_ID, "doctor"))
				.post()
				.uri("/api/recommendations-queries")
				.contentType(MediaType.APPLICATION_JSON)
				.bodyValue(validRecommendationBody())
				.exchange()
				.expectStatus().isOk()
				.expectBody()
				.jsonPath("$.items").isArray();

		Assertions.assertThat(recommendationServer.takeRequest(2, TimeUnit.SECONDS).getPath())
				.isEqualTo("/api/recommendations-queries");
	}

	private static String validDataBody() {
		return """
				{
				  "patientId": "%s",
				  "studyId": "study-1",
				  "startDate": "2025-01-01",
				  "endDate": "2025-01-02",
				  "dataTypes": ["glucose"]
				}
				""".formatted(PATIENT_ID);
	}

	private static String validAnalyticsBody() {
		return """
				{
				  "patientId": "%s",
				  "studyId": "study-1",
				  "startDate": "2025-01-01",
				  "endDate": "2025-01-02",
				  "analyticsTypes": ["trend"]
				}
				""".formatted(PATIENT_ID);
	}

	private static String validRecommendationBody() {
		return """
				{
				  "patientId": "%s",
				  "studyId": "study-1",
				  "startDate": "2025-01-01",
				  "endDate": "2025-01-02"
				}
				""".formatted(PATIENT_ID);
	}

	private static MockResponse jsonResponse(String body) {
		return new MockResponse()
				.setHeader("Content-Type", "application/json")
				.setBody(body);
	}

	private static Stream<Arguments> incompleteDataQueryBodies() {
		return Stream.of(
				Arguments.of("""
						{"studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02","dataTypes":["glucose"]}
						"""),
				Arguments.of("""
						{"patientId":"%s","startDate":"2025-01-01","endDate":"2025-01-02","dataTypes":["glucose"]}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","endDate":"2025-01-02","dataTypes":["glucose"]}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","startDate":"2025-01-01","dataTypes":["glucose"]}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02"}
						""".formatted(PATIENT_ID)));
	}

	private static Stream<Arguments> incompleteAnalyticsQueryBodies() {
		return Stream.of(
				Arguments.of("""
						{"studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02","analyticsTypes":["trend"]}
						"""),
				Arguments.of("""
						{"patientId":"%s","startDate":"2025-01-01","endDate":"2025-01-02","analyticsTypes":["trend"]}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","endDate":"2025-01-02","analyticsTypes":["trend"]}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","startDate":"2025-01-01","analyticsTypes":["trend"]}
						""".formatted(PATIENT_ID)),
				Arguments.of("""
						{"patientId":"%s","studyId":"study-1","startDate":"2025-01-01","endDate":"2025-01-02"}
						""".formatted(PATIENT_ID)));
	}

	private static Stream<Arguments> incompleteRecommendationBodies() {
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

	private static Stream<Arguments> incompleteUnassignPatientBodies() {
		return Stream.of(
				Arguments.of("""
						{"studyId":"study-1"}
						"""),
				Arguments.of("""
						{"doctorId":"%s"}
						""".formatted(DOCTOR_ID)));
	}

	private static Stream<Arguments> incompleteAssignPatientBodies() {
		return Stream.of(
				Arguments.of("""
						{"studyId":"study-1","studyName":"Estudio 1"}
						"""),
				Arguments.of("""
						{"doctorId":"%s","studyName":"Estudio 1"}
						""".formatted(DOCTOR_ID)),
				Arguments.of("""
						{"doctorId":"%s","studyId":"study-1"}
						""".formatted(DOCTOR_ID)));
	}
}
