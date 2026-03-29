package com.gluconext.analytics_api_composer.infrastructure.dto;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.gluconext.analytics_api_composer.domain.model.AnalyticRecord;
import com.gluconext.analytics_api_composer.infrastructure.dto.mapper.AnalyticsRecordMapper;

class AnalyticsRecordMapperTest {

    @Test
    @DisplayName("fromResponse mapea todos los campos del response al record")
    void fromResponse_mapsAllFieldsToRecord() {
        // Arrange
        AnalyticsResponse response = new AnalyticsResponse(
            "123",
            "456",
            95.5,
            1234567890L
        );

        // Act
        AnalyticRecord record = AnalyticsRecordMapper.fromResponse(response);

        // Assert
        assertThat(record.patientId()).isEqualTo("123");
        assertThat(record.studyId()).isEqualTo("456");
        assertThat(record.predictedValue()).isEqualTo(95.5);
        assertThat(record.predictedAt()).isEqualTo(1234567890L);
    }

    @Test
    @DisplayName("toResponse mapea todos los campos del record al response")
    void toResponse_mapsAllFieldsToResponse() {
        // Arrange
        AnalyticRecord record = new AnalyticRecord(
            "123",
            "456",
            95.5,
            1234567890L
        );

        // Act
        AnalyticsResponse response = AnalyticsRecordMapper.toResponse(record);

        // Assert
        assertThat(response.patient_id()).isEqualTo("123");
        assertThat(response.study_id()).isEqualTo("456");
        assertThat(response.predicted_value()).isEqualTo(95.5);
        assertThat(response.predicted_at()).isEqualTo(1234567890L);
    }

    @Test
    @DisplayName("fromResponse y toResponse son idempotentes")
    void fromResponseAndToResponse_areIdempotent() {
        // Arrange
        AnalyticsResponse original = new AnalyticsResponse(
            "123",
            "456",
            99.0,
            9876543210L
        );

        // Act
        AnalyticRecord record = AnalyticsRecordMapper.fromResponse(original);
        AnalyticsResponse roundTrip = AnalyticsRecordMapper.toResponse(record);

        // Assert
        assertThat(roundTrip).isEqualTo(original);
    }

    @Test
    @DisplayName("fromResponse mapea correctamente valores numéricos en cero")
    void fromResponse_mapsZeroNumericValues() {
        // Arrange
        AnalyticsResponse response = new AnalyticsResponse(
            "123",
            "456",
            0.0,
            0L
        );

        // Act
        AnalyticRecord record = AnalyticsRecordMapper.fromResponse(response);

        // Assert
        assertThat(record.predictedValue()).isEqualTo(0.0);
        assertThat(record.predictedAt()).isEqualTo(0L);
    }
}
