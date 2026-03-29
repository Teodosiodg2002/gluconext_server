package com.gluconext.analytics_api_composer.application.dto.mapper;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDateTime;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.gluconext.analytics_api_composer.application.dto.AnalyticsSearchRequest;
import com.gluconext.analytics_api_composer.domain.model.AnalyticsSearchCriteria;

class AnalyticsSearchMapperTest {

	@Test
	@DisplayName("fromRequest mapea todos los campos del request al criteria")
	void fromRequest_mapsAllFieldsToCriteria() {
		// Arrange
		LocalDateTime start = LocalDateTime.of(2025, 1, 1, 0, 0);
		LocalDateTime end = LocalDateTime.of(2025, 1, 31, 23, 59);
		AnalyticsSearchRequest request = new AnalyticsSearchRequest(
			"123",
			"456",
			start,
			end
		);

		// Act
		AnalyticsSearchCriteria criteria = AnalyticsSearchMapper.fromRequest(request);

		// Assert
		assertThat(criteria.patientId()).isEqualTo("123");
		assertThat(criteria.studyId()).isEqualTo("456");
		assertThat(criteria.startDate()).isEqualTo(start);
		assertThat(criteria.endDate()).isEqualTo(end);
	}

	@Test
	@DisplayName("fromRequest mapea correctamente con fechas en el mismo instante")
	void fromRequest_mapsSameInstantDates() {
		// Arrange
		LocalDateTime instant = LocalDateTime.of(2024, 6, 15, 10, 30);
		AnalyticsSearchRequest request = new AnalyticsSearchRequest(
			"123",
			"456",
			instant,
			instant
		);

		// Act
		AnalyticsSearchCriteria criteria = AnalyticsSearchMapper.fromRequest(request);

		// Assert
		assertThat(criteria.patientId()).isEqualTo("123");
		assertThat(criteria.studyId()).isEqualTo("456");
		assertThat(criteria.startDate()).isEqualTo(instant);
		assertThat(criteria.endDate()).isEqualTo(instant);
	}
}
