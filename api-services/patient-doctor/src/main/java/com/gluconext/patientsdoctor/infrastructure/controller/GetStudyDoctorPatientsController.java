package com.gluconext.patientsdoctor.infrastructure.controller;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.GetStudyDoctorPatientIdsUsecase;

@RestController
@RequestMapping("/api/studies")
public class GetStudyDoctorPatientsController {

    private final GetStudyDoctorPatientIdsUsecase getStudyDoctorPatientIdsUsecase;

    public GetStudyDoctorPatientsController(GetStudyDoctorPatientIdsUsecase getStudyDoctorPatientIdsUsecase) {
        this.getStudyDoctorPatientIdsUsecase = getStudyDoctorPatientIdsUsecase;
    }

    @GetMapping("/{studyId}/doctors/{doctorId}/patients")
    public List<String> getAssignedPatientIds(
            @PathVariable String studyId,
            @PathVariable String doctorId) {
        return getStudyDoctorPatientIdsUsecase.call(studyId, doctorId);
    }
}
