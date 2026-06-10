package com.gluconext.patientsdoctor.infrastructure.controller;

import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.gluconext.patientsdoctor.application.AssignPatientsToDoctorStudyUsecase;
import com.gluconext.patientsdoctor.application.DeletePatientDoctorUsecase;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.AssignPatientToStudyRequest;
import com.gluconext.patientsdoctor.infrastructure.controller.dto.UnassignPatientFromStudyRequest;

@RestController
@RequestMapping("/api/patients")
public class PostPatientDoctorController {

    private static final Logger log = LoggerFactory.getLogger(PostPatientDoctorController.class);

    private final AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase;
    private final DeletePatientDoctorUsecase deletePatientDoctorUsecase;

    public PostPatientDoctorController(
            AssignPatientsToDoctorStudyUsecase assignPatientsToDoctorStudyUseCase,
            DeletePatientDoctorUsecase deletePatientDoctorUsecase) {
        this.assignPatientsToDoctorStudyUseCase = assignPatientsToDoctorStudyUseCase;
        this.deletePatientDoctorUsecase = deletePatientDoctorUsecase;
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

    @DeleteMapping("/{patientId}/doctors")
    public void deletePatientDoctor(
            @PathVariable String patientId,
            @RequestBody UnassignPatientFromStudyRequest request) {
        log.debug(
                "DELETE /api/patients/{}/doctors recibido: studyId={}, doctorId={}",
                patientId,
                request.studyId(),
                request.doctorId());
        deletePatientDoctorUsecase.delete(patientId, request.doctorId(), request.studyId());
    }
}
