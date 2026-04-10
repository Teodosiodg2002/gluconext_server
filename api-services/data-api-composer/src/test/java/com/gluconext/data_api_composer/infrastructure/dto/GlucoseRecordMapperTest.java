package com.gluconext.data_api_composer.infrastructure.dto;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mapstruct.factory.Mappers;

import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.infrastructure.mapper.GlucoseRecordMapper;

class GlucoseRecordMapperTest {

	private static final String ID_1 = "550e8400-e29b-41d4-a716-446655440001";
	private static final String ID_2 = "550e8400-e29b-41d4-a716-446655440002";

	private final GlucoseRecordMapper mapper = Mappers.getMapper(GlucoseRecordMapper.class);

	@Test
	@DisplayName("fromResponse mapea todos los campos del response al record")
	void fromResponse_mapsAllFieldsToRecord() {
		GlucoseProcessorResponse response = new GlucoseProcessorResponse(
				ID_1,
				"123",
				"456",
				120.5,
				1234567890L,
				1234567890L);

		GlucoseRecord record = mapper.fromResponse(response);

		assertThat(record.id()).isEqualTo(ID_1);
		assertThat(record.patientId()).isEqualTo("123");
		assertThat(record.studyId()).isEqualTo("456");
		assertThat(record.glucoseValue()).isEqualTo(120.5);
		assertThat(record.measuredAt()).isEqualTo(1234567890L);
		assertThat(record.measuredAtRounded()).isEqualTo(1234567890L);
	}

	@Test
	@DisplayName("toResponse mapea todos los campos del record al response")
	void toResponse_mapsAllFieldsToResponse() {
		GlucoseRecord record = new GlucoseRecord(
				ID_1,
				"123",
				"456",
				120.5,
				1234567890L,
				1234567890L);

		GlucoseProcessorResponse response = mapper.toResponse(record);

		assertThat(response.id()).isEqualTo(ID_1);
		assertThat(response.patient_id()).isEqualTo("123");
		assertThat(response.study_id()).isEqualTo("456");
		assertThat(response.glucose_value()).isEqualTo(120.5);
		assertThat(response.measured_at()).isEqualTo(1234567890L);
		assertThat(response.measured_at_rounded()).isEqualTo(1234567890L);
	}

	@Test
	@DisplayName("fromResponse y toResponse son idempotentes")
	void fromResponseAndToResponse_areIdempotent() {
		GlucoseProcessorResponse original = new GlucoseProcessorResponse(
				ID_2,
				"123",
				"456",
				99.0,
				9876543210L,
				9876543210L);

		GlucoseRecord record = mapper.fromResponse(original);
		GlucoseProcessorResponse roundTrip = mapper.toResponse(record);

		assertThat(roundTrip).isEqualTo(original);
	}

	@Test
	@DisplayName("fromResponse mapea correctamente valores numéricos en cero")
	void fromResponse_mapsZeroNumericValues() {
		GlucoseProcessorResponse response = new GlucoseProcessorResponse(
				ID_1,
				"123",
				"456",
				0.0,
				0L,
				0L);

		GlucoseRecord record = mapper.fromResponse(response);

		assertThat(record.glucoseValue()).isEqualTo(0.0);
		assertThat(record.measuredAt()).isEqualTo(0L);
		assertThat(record.measuredAtRounded()).isEqualTo(0L);
	}
}
