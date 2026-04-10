package com.gluconext.data_api_composer.infrastructure.dto.mapper;

import static org.assertj.core.api.Assertions.assertThat;

import java.time.LocalDateTime;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.gluconext.data_api_composer.domain.model.DataSearchCriteria;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseProcessorRequest;
import com.gluconext.data_api_composer.infrastructure.mapper.GlucoseProcessorRequestMapper;

class GlucoseProcessorRequestMapperTest {

    @Test
    @DisplayName("fromCriteria mapea todos los campos del criteria al request")
    void fromCriteria_mapsAllFieldsToRequest() {
        // Arrange
        LocalDateTime start = LocalDateTime.of(2025, 1, 1, 0, 0);
        LocalDateTime end = LocalDateTime.of(2025, 1, 31, 23, 59);
        DataSearchCriteria criteria = new DataSearchCriteria(
            "123",
            "456",
            start,
            end,
            List.of("glucose")
        );

        // Act
        GlucoseProcessorRequest request = GlucoseProcessorRequestMapper.fromCriteria(criteria);

        // Assert
        assertThat(request.patientId()).isEqualTo("123");
        assertThat(request.studyId()).isEqualTo("456");
        assertThat(request.startDate()).isEqualTo(start);
        assertThat(request.endDate()).isEqualTo(end);
    }

    @Test
    @DisplayName("fromCriteria mapea correctamente con fechas en el mismo instante")
    void fromCriteria_mapsSameInstantDates() {
        // Arrange
        LocalDateTime instant = LocalDateTime.of(2025, 12, 31, 23, 59);
        DataSearchCriteria criteria = new DataSearchCriteria(
            "123",
            "456",
            instant,
            instant,
            List.of("glucose")
        );

        // Act
        GlucoseProcessorRequest request = GlucoseProcessorRequestMapper.fromCriteria(criteria);

        // Assert
        assertThat(request.patientId()).isEqualTo("123");
        assertThat(request.studyId()).isEqualTo("456");
        assertThat(request.startDate()).isEqualTo(instant);
        assertThat(request.endDate()).isEqualTo(instant);
    }
}
