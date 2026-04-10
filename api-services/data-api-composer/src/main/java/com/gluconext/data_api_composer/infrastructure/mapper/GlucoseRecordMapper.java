package com.gluconext.data_api_composer.infrastructure.mapper;

import org.mapstruct.Mapper;
import org.mapstruct.Mapping;

import com.gluconext.data_api_composer.domain.model.GlucoseRecord;
import com.gluconext.data_api_composer.infrastructure.dto.GlucoseProcessorResponse;

@Mapper(componentModel = "spring")
public interface GlucoseRecordMapper {
    @Mapping(target = "id", source = "id")
    @Mapping(target = "patientId", source = "patient_id")
    @Mapping(target = "studyId", source = "study_id")
    @Mapping(target = "glucoseValue", source = "glucose_value")
    @Mapping(target = "measuredAt", source = "measured_at")
    @Mapping(target = "measuredAtRounded", source = "measured_at_rounded")
    GlucoseRecord fromResponse(GlucoseProcessorResponse response);

    @Mapping(target = "patient_id", source = "patientId")
    @Mapping(target = "study_id", source = "studyId")
    @Mapping(target = "glucose_value", source = "glucoseValue")
    @Mapping(target = "measured_at", source = "measuredAt")
    @Mapping(target = "measured_at_rounded", source = "measuredAtRounded")
    GlucoseProcessorResponse toResponse(GlucoseRecord record);

}
