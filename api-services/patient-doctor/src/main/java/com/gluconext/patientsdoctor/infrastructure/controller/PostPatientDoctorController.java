package com.gluconext.patientsdoctor.infrastructure.controller;

import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.AssignPatientsToDoctorStudyUsecase;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.AssignPatientToStudyRequest;

@RestController
@RequestMapping("/api/patients")
public class PostPatientDoctorController {

    private static final Logger log = LoggerFactory.getLogger(PostPatientDoctorController.class);

    private final AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase;

    public PostPatientDoctorController(AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase) {
        this.assignPatientsToDoctorStudyUseCase = assignPatientsToDoctorStudyUseCase;
    }

    @PostMapping("/{patientId}/doctors")
    public void postPatientDoctor(
            @PathVariable String patientId,
            @RequestBody AssignPatientToStudyRequest request) {
        log.debug(
                "POST /api/patients/{}/doctors recibido: studyId={}, doctorId={}",
                patientId,
                request.studyId(),
                request.doctorId());
        assignPatientsToDoctorStudyUseCase.assign(
            request.doctorId(),
            request.studyId(),
            request.studyName(),
            List.of(patientId)
        );
    }
}
