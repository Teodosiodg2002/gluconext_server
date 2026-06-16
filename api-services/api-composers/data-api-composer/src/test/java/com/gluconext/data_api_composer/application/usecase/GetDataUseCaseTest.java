package com.gluconext.data_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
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

import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

import reactor.core.publisher.Mono;
import reactor.test.StepVerifier;

@ExtendWith(MockitoExtension.class)
class GetDataUseCaseTest {

    @Mock
    private DataProcessorPort dataProcessor;

    private GetDataUseCase useCase;

    @BeforeEach
    void setUp() {
        useCase = new GetDataUseCase(dataProcessor);
    }

    @Nested
    @DisplayName("getData")
    class GetData {

        @Test
        @DisplayName("cuando dataTypes incluye glucose y el port devuelve datos, la respuesta los incluye bajo esa clave")
        void whenDataTypesIncludeGlucose_andPortReturnsData_thenResponseContainsData() {
            // Arrange
            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);
            List<Map<String, Object>> records = List.of(
                    Map.of(
                            "id", "550e8400-e29b-41d4-a716-446655440001",
                            "patient_id", "123",
                            "study_id", "456",
                            "glucose_value", 100.0,
                            "measured_at", 1234567890L));
            when(dataProcessor.getData(any())).thenReturn(Mono.just(records));

            // Act & Assert
            StepVerifier.create(useCase.getData(criteria))
                    .assertNext(response -> assertThat(response.data().get(0)).isEqualTo(records.get(0)))
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando dataTypes está vacío, devuelve lista vacía")
        void whenDataTypesEmpty_thenReturnsEmptyData() {
            // Arrange
            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of(), null);
            when(dataProcessor.getData(any())).thenReturn(Mono.just(List.of()));

            // Act & Assert
            StepVerifier.create(useCase.getData(criteria))
                    .assertNext(response -> assertThat(response.data()).isEmpty())
                    .verifyComplete();
        }

        @Test
        @DisplayName("cuando el port lanza DataUnavailableException, propaga la excepción")
        void whenPortThrowsDataUnavailableException_thenPropagates() {
            // Arrange
            DataSearchCriteria criteria = new DataSearchCriteria(
                    "123", "456",
                    LocalDateTime.now(), LocalDateTime.now(),
                    List.of("glucose"), null);
            when(dataProcessor.getData(any()))
                    .thenReturn(Mono.error(new DataUnavailableException("Unavailable", new Throwable("Data unavailable"))));

            // Act & Assert
            StepVerifier.create(useCase.getData(criteria))
                    .expectError(DataUnavailableException.class)
                    .verify();
        }
    }
}
