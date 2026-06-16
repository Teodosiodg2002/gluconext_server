package com.gluconext.data_api_composer.infrastructure.adapter;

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

import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.config.DataApiProperties;
import com.gluconext.data_api_composer.infrastructure.config.ProcessorEntry;

import okhttp3.mockwebserver.MockResponse;
import okhttp3.mockwebserver.MockWebServer;
import reactor.test.StepVerifier;

class DataProcessorAdapterTest {

    private MockWebServer mockServer;
    private DataProcessorAdapter adapter;
    private String baseUrl;

    @BeforeEach
    void setUp() throws IOException {
        mockServer = new MockWebServer();
        mockServer.start();
        baseUrl = mockServer.url("/").toString().replaceAll("/$", "");

        WebClient webClient = WebClient.create();
        DataApiProperties dataApiProperties = new DataApiProperties();
        ProcessorEntry glucose = new ProcessorEntry();
        glucose.setDataType("glucose");
        glucose.setBaseUrl(baseUrl);
        glucose.setDataPath("/api/data");
        dataApiProperties.setProcessors(List.of(glucose));
        adapter = new DataProcessorAdapter(webClient, dataApiProperties);
    }

    @AfterEach
    void tearDown() throws IOException {
        mockServer.shutdown();
    }

    @Nested
    @DisplayName("getData")
    class GetData {

        @Test
        @DisplayName("cuando el servidor devuelve datos, mapea correctamente")
        void whenServerReturnsData_thenMapsToRecords() {
            // Arrange
            String jsonResponse = """
                [
                    {"id":"550e8400-e29b-41d4-a716-446655440001","patient_id":"123","study_id":"456","glucose_value":120.5,"measured_at":1234567890},
                    {"id":"550e8400-e29b-41d4-a716-446655440002","patient_id":"234","study_id":"567","glucose_value":95.0,"measured_at":1234567891}
                ]
                """;

            mockServer.enqueue(new MockResponse()
                    .setBody(jsonResponse)
                    .setHeader("Content-Type", "application/json"));

            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);

            // Act & Assert
            StepVerifier.create(adapter.getData(criteria))
                    .assertNext(result -> {
                        assertThat(result).hasSize(2);
                        assertThat(result.get(0).get("id")).isEqualTo("550e8400-e29b-41d4-a716-446655440001");
                        assertThat(result.get(0).get("patient_id")).isEqualTo("123");
                        assertThat(result.get(0).get("study_id")).isEqualTo("456");
                        assertThat(result.get(0).get("glucose_value")).isEqualTo(120.5);
                        assertThat(((Number) result.get(0).get("measured_at")).longValue()).isEqualTo(1234567890L);
                        assertThat(result.get(1).get("id")).isEqualTo("550e8400-e29b-41d4-a716-446655440002");
                    })
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando el servidor devuelve lista vacía, retorna lista vacía")
        void whenServerReturnsEmptyList_thenReturnsEmptyList() {
            // Arrange
            mockServer.enqueue(new MockResponse()
                    .setBody("[]")
                    .setHeader("Content-Type", "application/json"));

            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);

            // Act & Assert
            StepVerifier.create(adapter.getData(criteria))
                    .assertNext(result -> assertThat(result).isEmpty())
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando el único servidor falla, lanza DataUnavailableException")
        void whenOnlyServerFails_thenThrowsDataUnavailableException() {
            // Arrange
            mockServer.enqueue(new MockResponse().setResponseCode(500));

            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);

            // Act & Assert
            StepVerifier.create(adapter.getData(criteria))
                    .expectError(DataUnavailableException.class)
                    .verify();
        }

        @Test
        @DisplayName("cuando el servidor devuelve 404, retorna lista vacía")
        void whenServerReturns404_thenReturnsEmptyList() {
            // Arrange
            mockServer.enqueue(new MockResponse().setResponseCode(404));

            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);

            // Act & Assert
            StepVerifier.create(adapter.getData(criteria))
                    .assertNext(result -> assertThat(result).isEmpty())
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando un procesador falla y otro devuelve datos, agrega resultados parciales")
        void whenOneProcessorFailsAndAnotherReturnsData_thenReturnsPartialData() {
            // Arrange
            ProcessorEntry glucose = new ProcessorEntry();
            glucose.setDataType("glucose");
            glucose.setBaseUrl(baseUrl);
            glucose.setDataPath("/api/glucose");
            ProcessorEntry step = new ProcessorEntry();
            step.setDataType("step");
            step.setBaseUrl(baseUrl);
            step.setDataPath("/api/step");
            DataApiProperties properties = new DataApiProperties();
            properties.setProcessors(List.of(glucose, step));
            adapter = new DataProcessorAdapter(WebClient.create(), properties);

            mockServer.enqueue(new MockResponse()
                    .setBody("[{\"patient_id\":\"123\",\"study_id\":\"456\",\"glucose_value\":100.0}]")
                    .setHeader("Content-Type", "application/json"));
            mockServer.enqueue(new MockResponse().setResponseCode(500));

            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("all"), null);

            // Act & Assert
            StepVerifier.create(adapter.getData(criteria))
                    .assertNext(result -> {
                        assertThat(result).hasSize(1);
                        assertThat(result.get(0)).containsEntry("glucose_value", 100.0);
                    })
                    .verifyComplete();
        }
    }

    @Nested
    @DisplayName("getDataBatch")
    class GetDataBatch {

        @Test
        @DisplayName("cuando hay varias consultas de glucosa, usa el endpoint batch del processor")
        void whenMultipleGlucoseQueries_thenUsesProcessorBatchEndpoint() {
            mockServer.enqueue(new MockResponse()
                    .setBody("""
                            {
                              "results": [
                                [{"id":"1","patient_id":"123","glucose_value":95.0}],
                                [{"id":"2","patient_id":"789","glucose_value":120.0}]
                              ]
                            }
                            """)
                    .setHeader("Content-Type", "application/json"));

            DataSearchCriteria first = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);
            DataSearchCriteria second = new DataSearchCriteria(
                    "789", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);

            StepVerifier.create(adapter.getDataBatch(List.of(first, second)))
                    .assertNext(result -> {
                        assertThat(result).hasSize(2);
                        assertThat(result.get(0)).hasSize(1);
                        assertThat(result.get(0).get(0)).containsEntry("patient_id", "123");
                        assertThat(result.get(1).get(0)).containsEntry("patient_id", "789");
                    })
                    .verifyComplete();
        }
    }
}
