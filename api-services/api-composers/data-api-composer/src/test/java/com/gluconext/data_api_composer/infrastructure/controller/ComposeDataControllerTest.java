package com.gluconext.data_api_composer.infrastructure.controller;

import static org.mockito.ArgumentMatchers.argThat;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webflux.test.autoconfigure.WebFluxTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.reactive.server.WebTestClient;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.application.usecase.GetDataUseCase;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

import reactor.core.publisher.Mono;

@WebFluxTest(ComposeDataController.class)
class ComposeDataControllerTest {

    @Autowired
    private WebTestClient webTestClient;

    @MockitoBean
    private GetDataUseCase getDataUseCase;

    @Test
    @DisplayName("POST /api/data-queries con body válido devuelve 200 y el body del use case")
    void postDataSearch_withValidBody_returns200AndComposedData() {
        String body = """
            {
                "patientId": "123",
                "studyId": "456",
                "startDate": "2025-01-01T00:00:00",
                "endDate": "2025-01-31T23:59:59",
                "dataTypes": ["glucose"]
            }
            """;
        ComposedDataResponse response = new ComposedDataResponse(
            List.of(Map.of(
                "id", "550e8400-e29b-41d4-a716-446655440099",
                "patient_id", "123",
                "study_id", "456",
                "glucose_value", 95.0,
                "measured_at", 1234567890L
            ))
        );
        when(getDataUseCase.getData(argThat(ComposeDataControllerTest::isExpectedCriteria)))
            .thenReturn(Mono.just(response));

        webTestClient.post()
            .uri("/api/data-queries")
            .contentType(MediaType.APPLICATION_JSON)
            .bodyValue(body)
            .exchange()
            .expectStatus().isOk()
            .expectBody()
            .jsonPath("$.data").isArray()
            .jsonPath("$.data.length()").isEqualTo(1)
            .jsonPath("$.data[0].id").isEqualTo("550e8400-e29b-41d4-a716-446655440099")
            .jsonPath("$.data[0].patient_id").isEqualTo("123")
            .jsonPath("$.data[0].glucose_value").isEqualTo(95.0);

        verify(getDataUseCase).getData(argThat(ComposeDataControllerTest::isExpectedCriteria));
    }

    private static boolean isExpectedCriteria(DataSearchCriteria c) {
        return "123".equals(c.patientId())
            && "456".equals(c.studyId())
            && List.of("glucose").equals(c.dataTypes());
    }
}
