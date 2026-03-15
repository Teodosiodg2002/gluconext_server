package com.gluconext.data_api_composer.application.dto.mapper;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDateTime;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.gluconext.data_api_composer.application.dto.DataSearchRequest;
import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;

class DataSearchMapperTest {

	@Test
	@DisplayName("fromRequest mapea todos los campos del request al criteria")
	void fromRequest_mapsAllFieldsToCriteria() {
		// Arrange
		LocalDateTime start = LocalDateTime.of(2025, 1, 1, 0, 0);
		LocalDateTime end = LocalDateTime.of(2025, 1, 31, 23, 59);
		DataSearchRequest request = new DataSearchRequest(
			"123",
			"456",
			start,
			end,
			true,
			false,
			true
		);

		// Act
		DataSearchCriteria criteria = DataSearchMapper.fromRequest(request);

		// Assert
		assertThat(criteria.patientId()).isEqualTo("123");
		assertThat(criteria.studyId()).isEqualTo("456");
		assertThat(criteria.startDate()).isEqualTo(start);
		assertThat(criteria.endDate()).isEqualTo(end);
		assertThat(criteria.includeGlucose()).isTrue();
		assertThat(criteria.includeActivity()).isFalse();
		assertThat(criteria.includeSleep()).isTrue();
	}

	@Test
	@DisplayName("fromRequest mapea correctamente cuando todos los includes son false")
	void fromRequest_mapsAllFalseIncludes() {
		// Arrange
		LocalDateTime start = LocalDateTime.of(2024, 6, 15, 10, 30);
		LocalDateTime end = LocalDateTime.of(2024, 6, 20, 18, 0);
		DataSearchRequest request = new DataSearchRequest(
			"123",
			"456",
			start,
			end,
			false,
			false,
			false
		);

		// Act
		DataSearchCriteria criteria = DataSearchMapper.fromRequest(request);

		// Assert
		assertThat(criteria.patientId()).isEqualTo("123");
		assertThat(criteria.studyId()).isEqualTo("456");
		assertThat(criteria.includeGlucose()).isFalse();
		assertThat(criteria.includeActivity()).isFalse();
		assertThat(criteria.includeSleep()).isFalse();
	}
}
