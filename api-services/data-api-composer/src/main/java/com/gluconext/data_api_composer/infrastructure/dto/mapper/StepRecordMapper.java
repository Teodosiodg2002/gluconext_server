package com.gluconext.data_api_composer.infrastructure.dto.mapper;

import com.gluconext.data_api_composer.domain.model.StepRecord;
import com.gluconext.data_api_composer.infrastructure.dto.StepProcessorResponse;

public final class StepRecordMapper {

	private StepRecordMapper() {
	}

	public static StepRecord fromResponse(StepProcessorResponse response) {
		return new StepRecord(
				response.id(),
				response.patient_id(),
				response.study_id(),
				response.step_count(),
				response.measured_at());
	}

	public static StepProcessorResponse toResponse(StepRecord record) {
		return new StepProcessorResponse(
				record.id(),
				record.patientId(),
				record.studyId(),
				record.stepCount(),
				record.measuredAt());
	}
}
