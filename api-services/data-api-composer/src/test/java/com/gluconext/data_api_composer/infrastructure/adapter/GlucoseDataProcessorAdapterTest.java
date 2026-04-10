package com.gluconext.data_api_composer.infrastructure.adapter;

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
import org.mapstruct.factory.Mappers;
import org.springframework.http.HttpMethod;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestTemplate;

import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.infrastructure.mapper.GlucoseRecordMapper;

class GlucoseDataProcessorAdapterTest {

    private static final String BASE_URL = "http://localhost:8080";
    private RestTemplate restTemplate;
    private MockRestServiceServer mockServer;
    private GlucoseDataProcessorAdapter adapter;

    @BeforeEach
    void setUp() {
        restTemplate = new RestTemplate();
        mockServer = MockRestServiceServer.bindTo(restTemplate).build();
        adapter = new GlucoseDataProcessorAdapter(
            BASE_URL,
            restTemplate,
            Mappers.getMapper(GlucoseRecordMapper.class));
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

            mockServer.expect(requestTo(BASE_URL + "/api/data"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess(jsonResponse, APPLICATION_JSON));

            DataSearchCriteria criteria = new DataSearchCriteria(
                "123", "456",
                LocalDateTime.now(), LocalDateTime.now(),
                List.of("glucose")
            );

            // Act
            List<GlucoseRecord> result = adapter.getData(criteria);

            // Assert
            assertThat(result).hasSize(2);
            assertThat(result.get(0)).extracting(
                GlucoseRecord::id,
                GlucoseRecord::patientId,
                GlucoseRecord::studyId,
                GlucoseRecord::glucoseValue,
                GlucoseRecord::measuredAt
            ).containsExactly("550e8400-e29b-41d4-a716-446655440001", "123", "456", 120.5, 1234567890L);
            assertThat(result.get(1)).extracting(
                GlucoseRecord::id,
                GlucoseRecord::patientId,
                GlucoseRecord::studyId,
                GlucoseRecord::glucoseValue,
                GlucoseRecord::measuredAt
            ).containsExactly("550e8400-e29b-41d4-a716-446655440002", "234", "567", 95.0, 1234567891L);

            mockServer.verify();
        }

        @Test
        @DisplayName("cuando el servidor devuelve lista vacía, retorna lista vacía")
        void whenServerReturnsEmptyList_thenReturnsEmptyList() {
            mockServer.expect(requestTo(BASE_URL + "/api/data"))
                .andRespond(withSuccess("[]", APPLICATION_JSON));

            DataSearchCriteria criteria = new DataSearchCriteria(
                "123", "456",
                LocalDateTime.now(), LocalDateTime.now(),
                List.of("glucose")
            );

            List<GlucoseRecord> result = adapter.getData(criteria);

            assertThat(result).isEmpty();
            mockServer.verify();
        }

        @Test
        @DisplayName("cuando el servidor falla, lanza DataUnavailableException")
        void whenServerFails_thenThrowsDataUnavailableException() {
            // Arrange
            mockServer.expect(requestTo(BASE_URL + "/api/data"))
                .andRespond(withServerError());

            DataSearchCriteria criteria = new DataSearchCriteria(
                "123", "456",
                LocalDateTime.now(), LocalDateTime.now(),
                List.of("glucose")
            );

            // Act & Assert
            assertThatThrownBy(() -> adapter.getData(criteria))
                .isInstanceOf(DataUnavailableException.class)
                .hasMessageContaining("Data of type glucose is unavailable")
                .hasCauseInstanceOf(Exception.class);

            mockServer.verify();
        }
    }
}
