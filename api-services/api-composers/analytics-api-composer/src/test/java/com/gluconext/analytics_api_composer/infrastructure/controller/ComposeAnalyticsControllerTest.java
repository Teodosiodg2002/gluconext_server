package com.gluconext.analytics_api_composer.infrastructure.controller;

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

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.application.usecase.GetAnalyticsUseCase;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

import reactor.core.publisher.Mono;

@WebFluxTest(ComposeAnalyticsController.class)
class ComposeAnalyticsControllerTest {

    @Autowired
    private WebTestClient webTestClient;

    @MockitoBean
    private GetAnalyticsUseCase getAnalyticsUseCase;

    @Test
    @DisplayName("POST /api/analytics-queries con body válido devuelve 200 y el body del use case")
    void postAnalyticsSearch_withValidBody_returns200AndComposedAnalytics() {
        String body = """
            {
                "patientId": "123",
                "studyId": "456",
                "startDate": "2025-01-01T00:00:00",
                "endDate": "2025-01-31T23:59:59",
                "analyticsTypes": ["glucose_mean"]
            }
            """;
        ComposedAnalyticsResponse response = new ComposedAnalyticsResponse(
            List.of(Map.of(
                "patient_id", "123",
                "study_id", "456",
                "predicted_value", 95.0,
                "predicted_at", 1234567890L
            ))
        );
        when(getAnalyticsUseCase.getAnalytics(argThat(ComposeAnalyticsControllerTest::isExpectedCriteria)))
            .thenReturn(Mono.just(response));

        webTestClient.post()
            .uri("/api/analytics-queries")
            .contentType(MediaType.APPLICATION_JSON)
            .bodyValue(body)
            .exchange()
            .expectStatus().isOk()
            .expectBody()
            .jsonPath("$.analytics").isArray()
            .jsonPath("$.analytics.length()").isEqualTo(1)
            .jsonPath("$.analytics[0].patient_id").isEqualTo("123")
            .jsonPath("$.analytics[0].predicted_value").isEqualTo(95.0);

        verify(getAnalyticsUseCase).getAnalytics(argThat(ComposeAnalyticsControllerTest::isExpectedCriteria));
    }

    private static boolean isExpectedCriteria(AnalyticsSearchCriteria c) {
        return "123".equals(c.patientId())
            && "456".equals(c.studyId())
            && c.analyticsTypes() != null
            && c.analyticsTypes().equals(List.of("glucose_mean"));
    }
}
