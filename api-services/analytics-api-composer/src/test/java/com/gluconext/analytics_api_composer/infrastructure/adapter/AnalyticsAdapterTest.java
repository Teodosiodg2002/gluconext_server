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

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestTemplate;

import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;

class AnalyticsAdapterTest {

    private static final String BASE_URL = "http://localhost:6010";
    private RestTemplate restTemplate;
    private MockRestServiceServer mockServer;
    private AnalyticsAdapter adapter;

    @BeforeEach
    void setUp() {
        restTemplate = new RestTemplate();
        mockServer = MockRestServiceServer.bindTo(restTemplate).build();
        adapter = new AnalyticsAdapter(BASE_URL, restTemplate);
    }

    @Nested
    @DisplayName("getAnalytics")
    class GetAnalytics {

        @Test
        @DisplayName("cuando el servidor devuelve datos, mapea correctamente a AnalyticRecord")
        void whenServerReturnsData_thenMapsToAnalyticRecords() {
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
                LocalDateTime.now()
            );

            // Act
            List<AnalyticRecord> result = adapter.getAnalytics(criteria);

            // Assert
            assertThat(result).hasSize(2);
            assertThat(result.get(0)).extracting(
                AnalyticRecord::patientId,
                AnalyticRecord::studyId,
                AnalyticRecord::predictedValue,
                AnalyticRecord::predictedAt
            ).containsExactly("123", "456", 95.5, 1234567890L);
            assertThat(result.get(1)).extracting(
                AnalyticRecord::patientId,
                AnalyticRecord::studyId,
                AnalyticRecord::predictedValue,
                AnalyticRecord::predictedAt
            ).containsExactly("234", "567", 88.0, 1234567891L);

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
                LocalDateTime.now()
            );

            List<AnalyticRecord> result = adapter.getAnalytics(criteria);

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
                LocalDateTime.now()
            );

            // Act & Assert
            assertThatThrownBy(() -> adapter.getAnalytics(criteria))
                .isInstanceOf(AnalyticsUnavailableException.class)
                .hasMessageContaining("Analytics of analytics is unavailable")
                .hasCauseInstanceOf(Exception.class);

            mockServer.verify();
        }
    }
}
