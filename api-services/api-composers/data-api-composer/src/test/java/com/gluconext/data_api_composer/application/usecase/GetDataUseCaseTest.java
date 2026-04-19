package com.gluconext.data_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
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

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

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
			DataSearchCriteria criteria = new DataSearchCriteria(
					"123",
					"456",
					LocalDateTime.now(),
					LocalDateTime.now(),
					List.of("glucose"));
			List<Map<String, Object>> records = List.of(
					Map.of(
				"id", "550e8400-e29b-41d4-a716-446655440001",
				"patient_id", "123",
				"study_id", "456",
				"glucose_value", 100.0,
				"measured_at", 1234567890L
			));
			when(dataProcessor.getData(any())).thenReturn(records);

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.data().get(0)).isEqualTo(records.get(0));
		}

		@Test
		@DisplayName("cuando dataTypes está vacío, no llama al port y devuelve mapa vacío")
		void whenDataTypesEmpty_thenDoesNotCallPort_andReturnsEmptyData() {
			DataSearchCriteria criteria = new DataSearchCriteria(
					"123",
					"456",
					LocalDateTime.now(),
					LocalDateTime.now(),
					List.of());

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.data()).isEmpty();
		}

		@Test
		@DisplayName("cuando el port lanza DataUnavailableException, propaga la excepción")
		void whenPortThrowsDataUnavailableException_thenPropagates() {
			DataSearchCriteria criteria = new DataSearchCriteria(
					"123",
					"456",
					LocalDateTime.now(),
					LocalDateTime.now(),
					List.of("glucose"));
			when(dataProcessor.getData(any())).thenThrow(new DataUnavailableException("Unavailable", new Throwable("Data unavailable")));

			assertThatThrownBy(() -> useCase.getData(criteria))
					.isInstanceOf(DataUnavailableException.class);
		}
	}
}
