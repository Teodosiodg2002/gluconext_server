package com.gluconext.data_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import org.mockito.Mock;
import org.mockito.Mockito;
import org.mockito.junit.jupiter.MockitoExtension;

import com.gluconext.data_api_composer.application.dto.ComposedDataResponse;
import com.gluconext.data_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.domain.port.DataProcessorPort;

@ExtendWith(MockitoExtension.class)
class GetDataUseCaseTest {

	@Mock
	private DataProcessorPort<GlucoseRecord> glucosePort;

	private GetDataUseCase useCase;

	@DisplayName("getData")
	class GetData {

		@Test
		@DisplayName("cuando dataTypes incluye glucose y el port devuelve datos, la respuesta los incluye bajo esa clave")
		void whenDataTypesIncludeGlucose_andPortReturnsData_thenResponseContainsData() {
			DataSearchCriteria criteria = new DataSearchCriteria(
				"123", "456",
				LocalDateTime.now(), LocalDateTime.now(),
				List.of("glucose")
			);
			List<GlucoseRecord> records = List.of(
				new GlucoseRecord("123", "456", 100.0, 1234567890L)
			);
			when(glucosePort.getData(any())).thenReturn(records);

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.data()).containsEntry("glucose", records);
			verify(glucosePort).getData(criteria);
		}

		@Test
		@DisplayName("cuando dataTypes está vacío, no llama al port y devuelve mapa vacío")
		void whenDataTypesEmpty_thenDoesNotCallPort_andReturnsEmptyData() {
			DataSearchCriteria criteria = new DataSearchCriteria(
				"123", "456",
				LocalDateTime.now(), LocalDateTime.now(),
				List.of()
			);

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.data()).isEmpty();
			verify(glucosePort, Mockito.never()).getData(any());
		}

		@Test
		@DisplayName("cuando el port lanza DataUnavailableException, devuelve lista vacía bajo la clave y no propaga")
		void whenPortThrowsDataUnavailableException_thenReturnsEmptyListForType() {
			DataSearchCriteria criteria = new DataSearchCriteria(
				"123", "456",
				LocalDateTime.now(), LocalDateTime.now(),
				List.of("glucose")
			);
			when(glucosePort.getData(any())).thenThrow(new DataUnavailableException("Unavailable", new Throwable("Data unavailable")));

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.data()).containsEntry("glucose", List.of());
		}
	}
}
