package com.gluconext.data_api_composer.infrastructure.adapter;

import static org.assertj.core.api.Assertions.assertThat;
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

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.config.DataApiProperties;
import com.gluconext.data_api_composer.infrastructure.config.ProcessorEntry;

class DataProcessorAdapterTest {

    private static final String GLUCOSE_BASE_URL = "http://dummyUrl";

    private RestTemplate restTemplate;
    private MockRestServiceServer mockServer;
    private DataProcessorAdapter adapter;
    private DataApiProperties dataApiProperties;

    @BeforeEach
    void setUp() {
        restTemplate = new RestTemplate();
        mockServer = MockRestServiceServer.bindTo(restTemplate).build();
        dataApiProperties = new DataApiProperties();
        ProcessorEntry glucose = new ProcessorEntry();
        glucose.setDataType("glucose");
        glucose.setBaseUrl(GLUCOSE_BASE_URL);
        glucose.setDataPath("/api/data");
        dataApiProperties.setProcessors(List.of(glucose));
        adapter = new DataProcessorAdapter(restTemplate, dataApiProperties);
    }

    @Nested
    @DisplayName("getData")
    class GetData {

        @Test
        @DisplayName("cuando el servidor devuelve datos, mapea correctamente a GlucoseRecord")
        void whenServerReturnsData_thenMapsToGlucoseRecords() {
            // Arrange
            String jsonResponse = """
                [
                    {"id":"550e8400-e29b-41d4-a716-446655440001","patient_id":"123","study_id":"456","glucose_value":120.5,"measured_at":1234567890},
                    {"id":"550e8400-e29b-41d4-a716-446655440002","patient_id":"234","study_id":"567","glucose_value":95.0,"measured_at":1234567891}
                ]
                """;

            mockServer.expect(requestTo(GLUCOSE_BASE_URL + "/api/data"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess(jsonResponse, APPLICATION_JSON));

            DataSearchCriteria criteria = new DataSearchCriteria(
                "123", "456",
                LocalDateTime.now(), LocalDateTime.now(),
                List.of("glucose")
            );

            // Act
            List<Map<String, Object>> result = adapter.getData(criteria);

            // Assert
            assertThat(result).hasSize(2);
            assertThat(result.get(0).get("id")).isEqualTo("550e8400-e29b-41d4-a716-446655440001");
            assertThat(result.get(0).get("patient_id")).isEqualTo("123");
            assertThat(result.get(0).get("study_id")).isEqualTo("456");
            assertThat(result.get(0).get("glucose_value")).isEqualTo(120.5);
            assertThat(((Number) result.get(0).get("measured_at")).longValue()).isEqualTo(1234567890L);
            assertThat(result.get(1).get("id")).isEqualTo("550e8400-e29b-41d4-a716-446655440002");
            assertThat(result.get(1).get("patient_id")).isEqualTo("234");
            assertThat(result.get(1).get("study_id")).isEqualTo("567");
            assertThat(result.get(1).get("glucose_value")).isEqualTo(95.0);
            assertThat(((Number) result.get(1).get("measured_at")).longValue()).isEqualTo(1234567891L);

            mockServer.verify();
        }

        @Test
        @DisplayName("cuando el servidor devuelve lista vacía, retorna lista vacía")
        void whenServerReturnsEmptyList_thenReturnsEmptyList() {
            mockServer.expect(requestTo(GLUCOSE_BASE_URL + "/api/data"))
                .andRespond(withSuccess("[]", APPLICATION_JSON));

            DataSearchCriteria criteria = new DataSearchCriteria(
                "123", "456",
                LocalDateTime.now(), LocalDateTime.now(),
                List.of("glucose")
            );

            List<Map<String, Object>> result = adapter.getData(criteria);

            assertThat(result).isEmpty();
            mockServer.verify();
        }

        @Test
        @DisplayName("cuando el servidor falla, el adaptador traga el error y devuelve lista vacía")
        void whenServerFails_thenReturnsEmptyList() {
            mockServer.expect(requestTo(GLUCOSE_BASE_URL + "/api/data"))
                .andRespond(withServerError());

            DataSearchCriteria criteria = new DataSearchCriteria(
                "123", "456",
                LocalDateTime.now(), LocalDateTime.now(),
                List.of("glucose")
            );

            List<Map<String, Object>> result = adapter.getData(criteria);

            assertThat(result).isEmpty();
            mockServer.verify();
        }
    }
}
