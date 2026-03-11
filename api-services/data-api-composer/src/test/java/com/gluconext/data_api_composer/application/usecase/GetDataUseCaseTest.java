package com.gluconext.data_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import org.mockito.Mock;
import org.mockito.Mockito;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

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

	@BeforeEach
	void setUp() {
		useCase = new GetDataUseCase(glucosePort);
	}

	@Nested
	@DisplayName("getData")
	class GetData {

		@Test
		@DisplayName("cuando includeGlucose es true y el port devuelve datos, la respuesta los incluye")
		void whenIncludeGlucoseTrue_andPortReturnsData_thenResponseContainsData() {
			DataSearchCriteria criteria = new DataSearchCriteria(
				"user1", "study1",
				LocalDateTime.now(), LocalDateTime.now(),
				true, false, false
			);
			List<GlucoseRecord> records = List.of(
				new GlucoseRecord("user1", "study1", 100.0, 1234567890L)
			);
			when(glucosePort.getData(any())).thenReturn(records);

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.glucoseData()).isEqualTo(records);
			verify(glucosePort).getData(criteria);
		}

		@Test
		@DisplayName("cuando includeGlucose es false, no llama al port y devuelve lista vacía")
		void whenIncludeGlucoseFalse_thenDoesNotCallPort_andReturnsEmptyGlucose() {
			DataSearchCriteria criteria = new DataSearchCriteria(
				"user1", "study1",
				LocalDateTime.now(), LocalDateTime.now(),
				false, false, false
			);

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.glucoseData()).isEmpty();
			verify(glucosePort, Mockito.never()).getData(any());
		}

		@Test
		@DisplayName("cuando el port lanza DataUnavailableException, devuelve lista vacía y no propaga")
		void whenPortThrowsDataUnavailableException_thenReturnsEmptyList() {
			DataSearchCriteria criteria = new DataSearchCriteria(
				"user1", "study1",
				LocalDateTime.now(), LocalDateTime.now(),
				true, false, false
			);
			when(glucosePort.getData(any())).thenThrow(new DataUnavailableException("Unavailable", new Throwable("Data unavailable")));

			ComposedDataResponse response = useCase.getData(criteria);

			assertThat(response.glucoseData()).isEmpty();
		}
	}
}
