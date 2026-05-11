package com.gluconext.analytics_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;

import reactor.core.publisher.Mono;
import reactor.test.StepVerifier;

@ExtendWith(MockitoExtension.class)
class GetAnalyticsUseCaseTest {

    @Mock
    private AnalyticsPort analyticsPort;

    private GetAnalyticsUseCase useCase;

    @BeforeEach
    void setUp() {
        useCase = new GetAnalyticsUseCase(analyticsPort);
    }

    @Nested
    @DisplayName("getAnalytics")
    class GetData {

        @Test
        @DisplayName("cuando el port devuelve datos, la respuesta los incluye")
        void whenPortReturnsData_thenResponseContainsData() {
            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("all"));
            List<Map<String, Object>> records = List.of(
                    Map.of(
                            "patient_id", "123",
                            "study_id", "456",
                            "predicted_value", 100.0,
                            "predicted_at", 1234567890L));
            when(analyticsPort.getAnalytics(any())).thenReturn(Mono.just(records));

            StepVerifier.create(useCase.getAnalytics(criteria))
                    .assertNext(response -> assertThat(response.analytics()).isEqualTo(records))
                    .verifyComplete();

            verify(analyticsPort).getAnalytics(criteria);
        }

        @Test
        @DisplayName("cuando el port lanza AnalyticsUnavailableException, devuelve lista vacía y no propaga")
        void whenPortThrowsAnalyticsUnavailableException_thenReturnsEmptyList() {
            AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("all"));
            when(analyticsPort.getAnalytics(any()))
                    .thenReturn(Mono.error(new AnalyticsUnavailableException("analytics", new Throwable("Data unavailable"))));

            StepVerifier.create(useCase.getAnalytics(criteria))
                    .assertNext(response -> assertThat(response.analytics()).isEmpty())
                    .verifyComplete();
        }
    }
}
