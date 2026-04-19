package com.gluconext.analytics_api_composer.infrastructure.adapter;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.http.MediaType.APPLICATION_JSON;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withServerError;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestTemplate;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.infrastructure.config.AnalyticsApiProperties;
import com.gluconext.analytics_api_composer.infrastructure.config.ProcessorEntry;

class AnalyticsAdapterTest {

    private static final String BASE_URL = "http://localhost:6010";
    private RestTemplate restTemplate;
    private MockRestServiceServer mockServer;
    private AnalyticsAdapter adapter;

    @BeforeEach
    void setUp() {
        restTemplate = new RestTemplate();
        mockServer = MockRestServiceServer.bindTo(restTemplate).build();
        AnalyticsApiProperties properties = new AnalyticsApiProperties();
        ProcessorEntry entry = new ProcessorEntry();
        entry.setBaseUrl(BASE_URL);
        entry.setDataPath("/api/analytics-queries");
        entry.setDataType("glucose_mean");
        properties.setProcessors(List.of(entry));
        adapter = new AnalyticsAdapter(restTemplate, properties);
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

            mockServer.expect(requestTo(BASE_URL + "/api/analytics-queries"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess(jsonResponse, APPLICATION_JSON));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                "123",
                "456",
                LocalDateTime.now(),
                LocalDateTime.now(),
                List.of("glucose_mean")
            );

            // Act
            List<Map<String, Object>> result = adapter.getAnalytics(criteria);

            // Assert
            assertThat(result).hasSize(2);
            assertThat(result.get(0)).containsEntry("patient_id", "123")
                .containsEntry("study_id", "456")
                .containsEntry("predicted_value", 95.5);
            assertThat(result.get(1)).containsEntry("patient_id", "234")
                .containsEntry("study_id", "567")
                .containsEntry("predicted_value", 88.0);

            mockServer.verify();
        }

        @Test
        @DisplayName("cuando el servidor devuelve lista vacía, retorna lista vacía")
        void whenServerReturnsEmptyList_thenReturnsEmptyList() {
            mockServer.expect(requestTo(BASE_URL + "/api/analytics-queries"))
                .andRespond(withSuccess("[]", APPLICATION_JSON));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                "123",
                "456",
                LocalDateTime.now(),
                LocalDateTime.now(),
                List.of("glucose_mean")
            );

            List<Map<String, Object>> result = adapter.getAnalytics(criteria);

            assertThat(result).isEmpty();
            mockServer.verify();
        }

        @Test
        @DisplayName("cuando el servidor falla, lanza AnalyticsUnavailableException")
        void whenServerFails_thenThrowsAnalyticsUnavailableException() {
            // Arrange
            mockServer.expect(requestTo(BASE_URL + "/api/analytics-queries"))
                .andRespond(withServerError());

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                "123",
                "456",
                LocalDateTime.now(),
                LocalDateTime.now(),
                List.of("glucose_mean")
            );

            // Act & Assert
            assertThatThrownBy(() -> adapter.getAnalytics(criteria))
                .isInstanceOf(AnalyticsUnavailableException.class)
                .hasMessageContaining("Analytics of analytics is unavailable")
                .hasCauseInstanceOf(Exception.class);

            mockServer.verify();
        }

        @Test
        @DisplayName("cuando analyticsTypes no coincide con el dataType del processor, no llama al servicio")
        void whenAnalyticsTypesDoNotMatchProcessor_thenDoesNotCallRemote() {
            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                "123",
                "456",
                LocalDateTime.now(),
                LocalDateTime.now(),
                List.of("glucose_weight_linear")
            );

            List<Map<String, Object>> result = adapter.getAnalytics(criteria);

            assertThat(result).isEmpty();
            mockServer.verify();
        }

        @Test
        @DisplayName("cuando analyticsTypes coincide solo con un processor, solo se invoca ese")
        void whenTypesMatchOneProcessor_thenCallsOnlyThatOne() {
            ProcessorEntry mean = new ProcessorEntry();
            mean.setBaseUrl(BASE_URL);
            mean.setDataPath("/api/mean");
            mean.setDataType("glucose_mean");
            ProcessorEntry linear = new ProcessorEntry();
            linear.setBaseUrl(BASE_URL);
            linear.setDataPath("/api/linear");
            linear.setDataType("glucose_weight_linear");
            AnalyticsApiProperties properties = new AnalyticsApiProperties();
            properties.setProcessors(List.of(mean, linear));
            adapter = new AnalyticsAdapter(restTemplate, properties);

            String jsonResponse = """
                [
                    {"patient_id":"123","study_id":"456","predicted_value":1.0,"predicted_at":1}
                ]
                """;

            mockServer.expect(requestTo(BASE_URL + "/api/linear"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess(jsonResponse, APPLICATION_JSON));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                "123",
                "456",
                LocalDateTime.now(),
                LocalDateTime.now(),
                List.of("glucose_weight_linear")
            );

            List<Map<String, Object>> result = adapter.getAnalytics(criteria);

            assertThat(result).hasSize(1);
            mockServer.verify();
        }

        @Test
        @DisplayName("cuando analyticsTypes incluye all, invoca todos los processors")
        void whenAnalyticsTypesIsAll_thenCallsEveryProcessor() {
            ProcessorEntry mean = new ProcessorEntry();
            mean.setBaseUrl(BASE_URL);
            mean.setDataPath("/api/mean");
            mean.setDataType("glucose_mean");
            ProcessorEntry linear = new ProcessorEntry();
            linear.setBaseUrl(BASE_URL);
            linear.setDataPath("/api/linear");
            linear.setDataType("glucose_weight_linear");
            AnalyticsApiProperties properties = new AnalyticsApiProperties();
            properties.setProcessors(List.of(mean, linear));
            adapter = new AnalyticsAdapter(restTemplate, properties);

            mockServer.expect(requestTo(BASE_URL + "/api/mean"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess("[]", APPLICATION_JSON));
            mockServer.expect(requestTo(BASE_URL + "/api/linear"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess("[]", APPLICATION_JSON));

            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                "123",
                "456",
                LocalDateTime.now(),
                LocalDateTime.now(),
                List.of("all")
            );

            List<Map<String, Object>> result = adapter.getAnalytics(criteria);

            assertThat(result).isEmpty();
            mockServer.verify();
        }
    }
}
