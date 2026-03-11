package com.gluconext.analytics_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.exception.DataUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsProcessorPort;

@ExtendWith(MockitoExtension.class)
class GetAnalyticsUseCaseTest {

	@Mock
	private AnalyticsProcessorPort<AnalyticRecord> analyticsPort;

	private GetAnalyticsUseCase useCase;

	@BeforeEach
	void setUp() {
		useCase = new GetAnalyticsUseCase(analyticsPort);
	}

	@Nested
	@DisplayName("getAnalytics")
	class GetData {

		@Test
		@DisplayName("cuando includeGlucose es true y el port devuelve datos, la respuesta los incluye")
		void whenIncludeAnalyticsTrue_andPortReturnsData_thenResponseContainsData() {
			AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
				"user1", "study1",
				LocalDateTime.now(), LocalDateTime.now(),
				true, false, false
			);
			List<AnalyticRecord> records = List.of(
				new AnalyticRecord("user1", "study1", 100.0, 1234567890L)
			);
			when(analyticsPort.getAnalytics(any())).thenReturn(records);

			ComposedAnalyticsResponse response = useCase.getAnalytics(criteria);

			assertThat(response.analyticsData()).isEqualTo(records);
			verify(analyticsPort).getAnalytics(criteria);
		}

		@Test
		@DisplayName("cuando includeAnalytics es false, no llama al port y devuelve lista vacía")
		void whenIncludeAnalyticsFalse_thenDoesNotCallPort_andReturnsEmptyAnalytics() {
			AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
				"user1", "study1",
				LocalDateTime.now(), LocalDateTime.now(),
				false, false, false
			);

			ComposedAnalyticsResponse response = useCase.getAnalytics(criteria);

			assertThat(response.analyticsData()).isEmpty();
			verify(analyticsPort, org.mockito.Mockito.never()).getAnalytics(any());
		}

		@Test
		@DisplayName("cuando el port lanza AnalyticsUnavailableException, devuelve lista vacía y no propaga")
		void whenPortThrowsAnalyticsUnavailableException_thenReturnsEmptyList() {
			AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
				"user1", "study1",
				LocalDateTime.now(), LocalDateTime.now(),
				true, false, false
			);
			when(analyticsPort.getAnalytics(any())).thenThrow(new DataUnavailableException("Unavailable", new Throwable("Data unavailable")));

			ComposedAnalyticsResponse response = useCase.getAnalytics(criteria);

			assertThat(response.analyticsData()).isEmpty();
		}
	}
}
