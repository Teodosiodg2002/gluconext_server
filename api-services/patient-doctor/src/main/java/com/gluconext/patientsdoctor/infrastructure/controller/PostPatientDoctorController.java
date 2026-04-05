package com.gluconext.patientsdoctor.infrastructure.controller;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.AssignPatientsToDoctorStudyUsecase;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.AssignPatientsToStudyRequest;

@RestController
@RequestMapping("/api/patient-doctor")
public class PostPatientDoctorController {

    private static final Logger log = LoggerFactory.getLogger(PostPatientDoctorController.class);

    private final AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase;

    public PostPatientDoctorController(AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase) {
        this.assignPatientsToDoctorStudyUseCase = assignPatientsToDoctorStudyUseCase;
    }

    @PostMapping("/patient-doctor")
    public void postPatientsDoctor(@RequestBody AssignPatientsToStudyRequest request) {
        log.debug(
                "POST /patient-doctor recibido: studyId={}, doctorId={}, patientIds={}",
                request.studyId(),
                request.doctorId(),
                request.patientIds());
        assignPatientsToDoctorStudyUseCase.assign(
            request.doctorId(),
            request.studyId(),
            request.studyName(),
            request.patientIds()
        );
    }
}
