package com.gluconext.patientsdoctor.infrastructure.controller;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.AssignPatientsToDoctorStudyUsecase;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.AssignPatientsToStudyRequest;

@RestController
@RequestMapping("/api/patient-doctor")
public class PostPatientDoctorController {
    private final AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase;

    public PostPatientDoctorController(AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase) {
        this.assignPatientsToDoctorStudyUseCase = assignPatientsToDoctorStudyUseCase;
    }

    @PostMapping("/patient-doctor")
    public void postPatientsDoctor(@RequestBody AssignPatientsToStudyRequest request) {
        assignPatientsToDoctorStudyUseCase.assign(
            request.getDoctorUsername(),
            request.getStudyId(),
            request.getPatientIds()
        );
    }
}
