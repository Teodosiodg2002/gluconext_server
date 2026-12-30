package com.gluconext.analytics_api_composer.infrastructure.adapter;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.web.reactive.function.client.WebClient;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.infrastructure.config.AnalyticsApiProperties;
import com.gluconext.analytics_api_composer.infrastructure.config.ProcessorEntry;

import okhttp3.mockwebserver.Dispatcher;
import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import okhttp3.mockwebserver.RecordedRequest;
import reactor.test.StepVerifier;

class AnalyticsAdapterTest {

    private MockWebServer mockServer;
    private AnalyticsAdapter adapter;
    private String baseUrl;

    @BeforeEach
    void setUp() throws IOException {
        mockServer = new MockWebServer();
        mockServer.start();
        baseUrl = mockServer.url("/").toString().replaceAll("/$", "");

        WebClient webClient = WebClient.create();
        AnalyticsApiProperties properties = new AnalyticsApiProperties();
        ProcessorEntry entry = new ProcessorEntry();
        entry.setBaseUrl(baseUrl);
        entry.setDataPath("/api/analytics-queries");
        entry.setDataType("glucose_mean");
        properties.setProcessors(List.of(entry));
        adapter = new AnalyticsAdapter(webClient, properties);
    }

    @AfterEach
    void tearDown() throws IOException {
        mockServer.shutdown();
    }

    @Nested
    @DisplayName("getAnalytics")
    class GetAnalytics {

        @Test
        @DisplayName("cuando el servidor devuelve datos, devuelve mapas")
        void whenServerReturnsData_thenReturnsMappedData() {
            // Arrange
            String jsonResponse = """
                [
                    {"patient_id":"123","study_id":"456","predicted_value":95.5,"predicted_at":1234567890},
                    {"patient_id":"234","study_id":"567","predicted_value":88.0,"predicted_at":1234567891}
                ]
                """;

            mockServer.enqueue(new MockResponse()
                    .setBody(jsonResponse)
                    .setHeader("Content-Type", "application/json"));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_mean"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> {
                        assertThat(result).hasSize(2);
                        assertThat(result.get(0)).containsEntry("patient_id", "123")
                                .containsEntry("study_id", "456")
                                .containsEntry("predicted_value", 95.5);
                        assertThat(result.get(1)).containsEntry("patient_id", "234")
                                .containsEntry("study_id", "567")
                                .containsEntry("predicted_value", 88.0);
                    })
                    .verifyComplete();
        }

        // TFM (US #7, tarea #12): la web necesita saber qué modelo hizo la predicción.
        @Test
        @DisplayName("cuando la predicción trae el nombre del modelo, lo devuelve sin cambios")
        void whenPredictionHasModelName_thenKeepsIt() {
            // Arrange
            mockServer.enqueue(new MockResponse()
                    .setBody("[{\"analytics_type\":\"glucose_model\",\"model_name\":\"modelo-2\",\"predicted_value\":189.16}]")
                    .setHeader("Content-Type", "application/json"));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_mean"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> assertThat(result.get(0))
                            .containsEntry("analytics_type", "glucose_model")
                            .containsEntry("model_name", "modelo-2"))
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando el servidor devuelve lista vacía, retorna lista vacía")
        void whenServerReturnsEmptyList_thenReturnsEmptyList() {
            // Arrange
            mockServer.enqueue(new MockResponse()
                    .setBody("[]")
                    .setHeader("Content-Type", "application/json"));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_mean"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> assertThat(result).isEmpty())
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando el único servidor falla, lanza AnalyticsUnavailableException")
        void whenOnlyServerFails_thenThrowsAnalyticsUnavailableException() {
            // Arrange
            mockServer.enqueue(new MockResponse().setResponseCode(500));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_mean"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .expectErrorMatches(e -> e instanceof AnalyticsUnavailableException
                            && e.getMessage().contains("Analytics of analytics is unavailable"))
                    .verify();
        }

        @Test
        @DisplayName("cuando el servidor devuelve 404, retorna lista vacía")
        void whenServerReturns404_thenReturnsEmptyList() {
            // Arrange
            mockServer.enqueue(new MockResponse().setResponseCode(404));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_mean"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> assertThat(result).isEmpty())
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando un servicio falla y otro devuelve datos, agrega resultados parciales")
        void whenOneServiceFailsAndAnotherReturnsData_thenReturnsPartialData() {
            // Arrange
            ProcessorEntry mean = new ProcessorEntry();
            mean.setBaseUrl(baseUrl);
            mean.setDataPath("/api/mean");
            mean.setDataType("glucose_mean");
            ProcessorEntry linear = new ProcessorEntry();
            linear.setBaseUrl(baseUrl);
            linear.setDataPath("/api/linear");
            linear.setDataType("glucose_weight_linear");
            AnalyticsApiProperties properties = new AnalyticsApiProperties();
            properties.setProcessors(List.of(mean, linear));
            adapter = new AnalyticsAdapter(WebClient.create(), properties);

            mockServer.enqueue(new MockResponse()
                    .setBody("[{\"patient_id\":\"123\",\"study_id\":\"456\",\"predicted_value\":95.5}]")
                    .setHeader("Content-Type", "application/json"));
            mockServer.enqueue(new MockResponse().setResponseCode(500));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("all"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> {
                        assertThat(result).hasSize(1);
                        assertThat(result.get(0)).containsEntry("predicted_value", 95.5);
                    })
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando analyticsTypes no coincide con el dataType del processor, no llama al servicio")
        void whenAnalyticsTypesDoNotMatchProcessor_thenDoesNotCallRemote() {
            // Arrange
            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_weight_linear"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> assertThat(result).isEmpty())
                    .verifyComplete();

            // Assert
            assertThat(mockServer.getRequestCount()).isZero();
        }

        @Test
        @DisplayName("cuando analyticsTypes coincide solo con un processor, solo se invoca ese")
        void whenTypesMatchOneProcessor_thenCallsOnlyThatOne() {
            // Arrange
            ProcessorEntry mean = new ProcessorEntry();
            mean.setBaseUrl(baseUrl);
            mean.setDataPath("/api/mean");
            mean.setDataType("glucose_mean");
            ProcessorEntry linear = new ProcessorEntry();
            linear.setBaseUrl(baseUrl);
            linear.setDataPath("/api/linear");
            linear.setDataType("glucose_weight_linear");
            AnalyticsApiProperties properties = new AnalyticsApiProperties();
            properties.setProcessors(List.of(mean, linear));
            adapter = new AnalyticsAdapter(WebClient.create(), properties);

            String jsonResponse = """
                [{"patient_id":"123","study_id":"456","predicted_value":1.0,"predicted_at":1}]
                """;

            mockServer.enqueue(new MockResponse()
                    .setBody(jsonResponse)
                    .setHeader("Content-Type", "application/json"));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose_weight_linear"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> assertThat(result).hasSize(1))
                    .verifyComplete();

            // Assert
            assertThat(mockServer.getRequestCount()).isEqualTo(1);
        }

        @Test
        @DisplayName("cuando analyticsTypes incluye all, invoca todos los processors")
        void whenAnalyticsTypesIsAll_thenCallsEveryProcessor() {
            // Arrange
            ProcessorEntry mean = new ProcessorEntry();
            mean.setBaseUrl(baseUrl);
            mean.setDataPath("/api/mean");
            mean.setDataType("glucose_mean");
            ProcessorEntry linear = new ProcessorEntry();
            linear.setBaseUrl(baseUrl);
            linear.setDataPath("/api/linear");
            linear.setDataType("glucose_weight_linear");
            AnalyticsApiProperties properties = new AnalyticsApiProperties();
            properties.setProcessors(List.of(mean, linear));
            adapter = new AnalyticsAdapter(WebClient.create(), properties);

            mockServer.enqueue(new MockResponse()
                    .setBody("[]")
                    .setHeader("Content-Type", "application/json"));
            mockServer.enqueue(new MockResponse()
                    .setBody("[]")
                    .setHeader("Content-Type", "application/json"));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("all"));

            // Act & Assert
            StepVerifier.create(adapter.getAnalytics(criteria))
                    .assertNext(result -> assertThat(result).isEmpty())
                    .verifyComplete();

            // Assert
            assertThat(mockServer.getRequestCount()).isEqualTo(2);
        }
    }
}
