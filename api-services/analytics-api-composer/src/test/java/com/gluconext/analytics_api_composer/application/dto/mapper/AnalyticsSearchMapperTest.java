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
		LocalDateTime start = LocalDateTime.of(2025, 1, 1, 0, 0);
		LocalDateTime end = LocalDateTime.of(2025, 1, 31, 23, 59);
		AnalyticsSearchRequest request = new AnalyticsSearchRequest(
			"user-1",
			"study-1",
			start,
			end,
			true,
			false,
			true
		);

		AnalyticsSearchCriteria criteria = AnalyticsSearchMapper.fromRequest(request);

		assertThat(criteria.patientId()).isEqualTo("user-1");
		assertThat(criteria.studyId()).isEqualTo("study-1");
		assertThat(criteria.startDate()).isEqualTo(start);
		assertThat(criteria.endDate()).isEqualTo(end);
	}
}
