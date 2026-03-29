package com.gluconext.data_api_composer.infrastructure.dto;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.infrastructure.dto.mapper.GlucoseRecordMapper;

class GlucoseRecordMapperTest {

    @Test
    @DisplayName("fromResponse mapea todos los campos del response al record")
    void fromResponse_mapsAllFieldsToRecord() {
        // Arrange
        GlucoseProcessorResponse response = new GlucoseProcessorResponse(
            "123",
            "456",
            120.5,
            1234567890L
        );

        // Act
        GlucoseRecord record = GlucoseRecordMapper.fromResponse(response);

        // Assert
        assertThat(record.patientId()).isEqualTo("123");
        assertThat(record.studyId()).isEqualTo("456");
        assertThat(record.glucoseValue()).isEqualTo(120.5);
        assertThat(record.measuredAt()).isEqualTo(1234567890L);
    }

    @Test
    @DisplayName("toResponse mapea todos los campos del record al response")
    void toResponse_mapsAllFieldsToResponse() {
        // Arrange
        GlucoseRecord record = new GlucoseRecord(
            "123",
            "456",
            120.5,
            1234567890L
        );

        // Act
        GlucoseProcessorResponse response = GlucoseRecordMapper.toResponse(record);

        // Assert
        assertThat(response.patient_id()).isEqualTo("123");
        assertThat(response.study_id()).isEqualTo("456");
        assertThat(response.glucose_value()).isEqualTo(120.5);
        assertThat(response.measured_at()).isEqualTo(1234567890L);
    }

    @Test
    @DisplayName("fromResponse y toResponse son idempotentes")
    void fromResponseAndToResponse_areIdempotent() {
        // Arrange
        GlucoseProcessorResponse original = new GlucoseProcessorResponse(
            "123",
            "456",
            99.0,
            9876543210L
        );

        // Act
        GlucoseRecord record = GlucoseRecordMapper.fromResponse(original);
        GlucoseProcessorResponse roundTrip = GlucoseRecordMapper.toResponse(record);

        // Assert
        assertThat(roundTrip).isEqualTo(original);
    }

    @Test
    @DisplayName("fromResponse mapea correctamente valores numéricos en cero")
    void fromResponse_mapsZeroNumericValues() {
        // Arrange
        GlucoseProcessorResponse response = new GlucoseProcessorResponse(
            "123",
            "456",
            0.0,
            0L
        );

        // Act
        GlucoseRecord record = GlucoseRecordMapper.fromResponse(response);

        // Assert
        assertThat(record.glucoseValue()).isEqualTo(0.0);
        assertThat(record.measuredAt()).isEqualTo(0L);
    }
}
