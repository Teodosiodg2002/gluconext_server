package com.gluconext.analytics_api_composer.application.usecase;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import com.gluconext.analytics_api_composer.application.dto.ComposedAnalyticsResponse;
import com.gluconext.analytics_api_composer.domain.exception.AnalyticsUnavailableException;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;
import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.domain.port.AnalyticsPort;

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
			// Arrange
			AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
				"123", "456",
				LocalDateTime.now(), LocalDateTime.now()
			);
			List<AnalyticRecord> records = List.of(
				new AnalyticRecord("123", "456", 100.0, 1234567890L)
			);
			when(analyticsPort.getAnalytics(any())).thenReturn(records);

			// Act
			ComposedAnalyticsResponse response = useCase.getAnalytics(criteria);

			// Assert
			assertThat(response.analyticsData()).isEqualTo(records);
			verify(analyticsPort).getAnalytics(criteria);
		}

		@Test
		@DisplayName("cuando el port lanza AnalyticsUnavailableException, devuelve lista vacía y no propaga")
		void whenPortThrowsAnalyticsUnavailableException_thenReturnsEmptyList() {
			// Arrange
			AnalyticsSearchCriteria criteria = new AnalyticsSearchCriteria(
				"123", "456",
				LocalDateTime.now(), LocalDateTime.now()
			);
			when(analyticsPort.getAnalytics(any())).thenThrow(new AnalyticsUnavailableException("analytics", new Throwable("Data unavailable")));

			// Act
			ComposedAnalyticsResponse response = useCase.getAnalytics(criteria);

			// Assert
			assertThat(response.analyticsData()).isEmpty();
		}
	}
}
